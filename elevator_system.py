import tkinter as tk
from tkinter import ttk
import threading
import time
from enum import Enum
from collections import deque
import queue
import math

class Direction(Enum):
    UP = "上行"
    DOWN = "下行"
    IDLE = "空闲"

class ElevatorState(Enum):
    IDLE = "空闲"
    MOVING_UP = "上行"
    MOVING_DOWN = "下行"
    DOORS_OPEN = "开门"
    DOORS_CLOSING = "关门"
    MAINTENANCE = "维护"

class RequestType(Enum):
    INTERNAL = "内部请求"
    EXTERNAL_UP = "外部上行"
    EXTERNAL_DOWN = "外部下行"

class ElevatorRequest:
    def __init__(self, floor, request_type, timestamp=None):
        self.floor = floor
        self.request_type = request_type
        self.timestamp = timestamp if timestamp else time.time()
        self.assigned_elevator = None

class Elevator:
    def __init__(self, elevator_id, floors=10):
        self.elevator_id = elevator_id
        self.current_floor = 1
        self.target_floors = set()  # 目标楼层集合
        self.assigned_requests = []  # 分配给此电梯的请求
        self.state = ElevatorState.IDLE
        self.direction = Direction.IDLE
        self.max_floors = floors
        self.min_floors = 1
        self.door_open_time = 1.5  # 开门时间（秒）
        self.move_time = 0.8       # 移动一层楼的时间（秒）
        self.is_running = True
        self.load = 0              # 当前负载（请求数量）
        self.last_activity = time.time()
        self.maintenance_mode = False
        
    def add_request(self, request):
        """添加请求到电梯"""
        if request.request_type == RequestType.INTERNAL:
            self.target_floors.add(request.floor)
        else:
            self.assigned_requests.append(request)
        self.load = len(self.target_floors) + len(self.assigned_requests)
        request.assigned_elevator = self.elevator_id
        return True
    
    def get_efficiency_score(self, request_floor, request_direction):
        """计算处理请求的效率分数（越小越好）"""
        if self.maintenance_mode or not self.is_running:
            return float('inf')
        
        # 基础距离
        distance = abs(self.current_floor - request_floor)
        
        # 方向匹配奖励
        direction_bonus = 0
        if self.direction == Direction.IDLE:
            direction_bonus = 0  # 空闲状态，无方向奖励
        elif ((self.direction == Direction.UP and request_direction == Direction.UP and request_floor > self.current_floor) or
              (self.direction == Direction.DOWN and request_direction == Direction.DOWN and request_floor < self.current_floor)):
            direction_bonus = -5  # 同向且在路径上，给予奖励
        elif ((self.direction == Direction.UP and request_direction == Direction.DOWN) or
              (self.direction == Direction.DOWN and request_direction == Direction.UP)):
            direction_bonus = 10  # 反向，增加成本
        
        # 负载惩罚
        load_penalty = self.load * 2
        
        # 计算总分数
        score = distance + direction_bonus + load_penalty
        return max(0, score)
    
    def get_next_floor(self):
        """获取下一个目标楼层（SCAN算法）"""
        # 收集所有楼层请求
        all_floors = set(self.target_floors)
        for request in self.assigned_requests:
            all_floors.add(request.floor)
        
        if not all_floors:
            return None
        
        if self.direction == Direction.UP or self.direction == Direction.IDLE:
            # 查找同方向的请求
            up_floors = [f for f in all_floors if f > self.current_floor]
            if up_floors:
                return min(up_floors)
            
            # 如果没有上行请求，查找下行请求
            down_floors = [f for f in all_floors if f < self.current_floor]
            if down_floors:
                return max(down_floors)
                
        elif self.direction == Direction.DOWN:
            # 查找同方向的请求
            down_floors = [f for f in all_floors if f < self.current_floor]
            if down_floors:
                return max(down_floors)
                
            # 如果没有下行请求，查找上行请求
            up_floors = [f for f in all_floors if f > self.current_floor]
            if up_floors:
                return min(up_floors)
        
        return None
    
    def should_stop_at_floor(self, floor):
        """判断是否应该在某楼层停靠"""
        # 如果是目标楼层，必须停靠
        if floor in self.target_floors:
            return True
        
        # 检查分配的请求
        for request in self.assigned_requests:
            if request.floor == floor:
                # 检查方向是否匹配
                if self.direction == Direction.UP and request.request_type == RequestType.EXTERNAL_UP:
                    return True
                elif self.direction == Direction.DOWN and request.request_type == RequestType.EXTERNAL_DOWN:
                    return True
                elif self.direction == Direction.IDLE:
                    return True
        
        return False
    
    def remove_requests(self, floor):
        """移除指定楼层的请求"""
        self.target_floors.discard(floor)
        # 移除完成的外部请求
        self.assigned_requests = [req for req in self.assigned_requests if req.floor != floor]
        self.load = len(self.target_floors) + len(self.assigned_requests)
    
    def move_to_floor(self, target_floor):
        """移动到指定楼层"""
        self.last_activity = time.time()
        
        if target_floor > self.current_floor:
            self.direction = Direction.UP
            self.state = ElevatorState.MOVING_UP
            while self.current_floor < target_floor and self.is_running:
                time.sleep(self.move_time)
                self.current_floor += 1
                # 检查是否需要在中间楼层停靠
                if self.should_stop_at_floor(self.current_floor):
                    self.open_doors()
                    if self.current_floor == target_floor:
                        break
        elif target_floor < self.current_floor:
            self.direction = Direction.DOWN
            self.state = ElevatorState.MOVING_DOWN
            while self.current_floor > target_floor and self.is_running:
                time.sleep(self.move_time)
                self.current_floor -= 1
                # 检查是否需要在中间楼层停靠
                if self.should_stop_at_floor(self.current_floor):
                    self.open_doors()
                    if self.current_floor == target_floor:
                        break
        
        # 到达目标楼层
        if self.current_floor == target_floor:
            self.open_doors()
    
    def open_doors(self):
        """开门"""
        self.state = ElevatorState.DOORS_OPEN
        self.remove_requests(self.current_floor)
        time.sleep(self.door_open_time)
        self.state = ElevatorState.DOORS_CLOSING
        time.sleep(0.3)  # 关门时间
    
    def run(self):
        """电梯主运行循环"""
        while self.is_running:
            if self.maintenance_mode:
                self.state = ElevatorState.MAINTENANCE
                time.sleep(1)
                continue
                
            next_floor = self.get_next_floor()
            if next_floor is not None:
                self.move_to_floor(next_floor)
            else:
                self.state = ElevatorState.IDLE
                self.direction = Direction.IDLE
                time.sleep(0.1)  # 短暂等待
    
    def stop(self):
        """停止电梯运行"""
        self.is_running = False
        
    def set_maintenance_mode(self, enabled):
        """设置维护模式"""
        self.maintenance_mode = enabled
        if enabled:
            self.state = ElevatorState.MAINTENANCE

class ElevatorManager:
    """多电梯管理系统"""
    def __init__(self, num_elevators=5, floors=10):
        self.num_elevators = num_elevators
        self.floors = floors
        self.elevators = []
        self.pending_requests = queue.Queue()
        self.request_history = []
        self.is_running = True
        
        # 创建电梯
        for i in range(num_elevators):
            elevator = Elevator(elevator_id=i+1, floors=floors)
            self.elevators.append(elevator)
            # 启动电梯运行线程
            thread = threading.Thread(target=elevator.run, daemon=True)
            thread.start()
        
        # 启动请求分配线程
        self.dispatcher_thread = threading.Thread(target=self._request_dispatcher, daemon=True)
        self.dispatcher_thread.start()
        
    def add_internal_request(self, elevator_id, floor):
        """添加内部请求（特定电梯内的按钮）"""
        if 1 <= elevator_id <= self.num_elevators and 1 <= floor <= self.floors:
            elevator = self.elevators[elevator_id - 1]
            request = ElevatorRequest(floor, RequestType.INTERNAL)
            elevator.add_request(request)
            self.request_history.append(request)
            print(f"电梯{elevator_id}内部请求: {floor}楼")
            return True
        return False
        
    def add_external_request(self, floor, direction):
        """添加外部请求（楼层呼叫按钮）"""
        # 验证楼层和方向的有效性
        if not (1 <= floor <= self.floors):
            return False
        if floor == 1 and direction == Direction.DOWN:
            return False
        if floor == self.floors and direction == Direction.UP:
            return False
            
        request_type = RequestType.EXTERNAL_UP if direction == Direction.UP else RequestType.EXTERNAL_DOWN
        request = ElevatorRequest(floor, request_type)
        self.pending_requests.put(request)
        self.request_history.append(request)
        print(f"外部请求: {floor}楼 {direction.value}")
        return True
        
    def _request_dispatcher(self):
        """请求分配器 - 将外部请求分配给最合适的电梯"""
        while self.is_running:
            try:
                request = self.pending_requests.get(timeout=1)
                best_elevator = self._find_best_elevator(request)
                if best_elevator:
                    best_elevator.add_request(request)
                    print(f"请求分配: {request.floor}楼{request.request_type.value} -> 电梯{best_elevator.elevator_id}")
            except queue.Empty:
                continue
                
    def _find_best_elevator(self, request):
        """找到处理请求的最佳电梯"""
        best_elevator = None
        best_score = float('inf')
        
        # 确定请求方向
        request_direction = Direction.UP if request.request_type == RequestType.EXTERNAL_UP else Direction.DOWN
        
        for elevator in self.elevators:
            if elevator.maintenance_mode or not elevator.is_running:
                continue
                
            score = elevator.get_efficiency_score(request.floor, request_direction)
            if score < best_score:
                best_score = score
                best_elevator = elevator
                
        return best_elevator
        
    def get_elevator_status(self):
        """获取所有电梯的状态"""
        status = []
        for elevator in self.elevators:
            status.append({
                'id': elevator.elevator_id,
                'floor': elevator.current_floor,
                'state': elevator.state.value,
                'direction': elevator.direction.value,
                'load': elevator.load,
                'target_floors': sorted(list(elevator.target_floors)),
                'assigned_requests': len(elevator.assigned_requests),
                'maintenance': elevator.maintenance_mode
            })
        return status
        
    def emergency_stop_all(self):
        """紧急停止所有电梯"""
        for elevator in self.elevators:
            elevator.stop()
        print("所有电梯紧急停止！")
        
    def resume_all(self):
        """恢复所有电梯运行"""
        for elevator in self.elevators:
            if not elevator.is_running:
                elevator.is_running = True
                thread = threading.Thread(target=elevator.run, daemon=True)
                thread.start()
        print("所有电梯恢复运行")
        
    def set_elevator_maintenance(self, elevator_id, enabled):
        """设置电梯维护模式"""
        if 1 <= elevator_id <= self.num_elevators:
            self.elevators[elevator_id - 1].set_maintenance_mode(enabled)
            status = "进入维护" if enabled else "退出维护"
            print(f"电梯{elevator_id} {status}模式")
            
    def get_system_statistics(self):
        """获取系统统计信息"""
        active_elevators = sum(1 for e in self.elevators if e.is_running and not e.maintenance_mode)
        total_load = sum(e.load for e in self.elevators)
        avg_load = total_load / len(self.elevators) if self.elevators else 0
        
        return {
            'active_elevators': active_elevators,
            'total_requests': len(self.request_history),
            'pending_requests': self.pending_requests.qsize(),
            'average_load': avg_load
        }
        
    def stop(self):
        """停止整个系统"""
        self.is_running = False
        self.emergency_stop_all()

class ElevatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("多电梯协同控制系统")
        self.root.geometry("1400x800")
        
        # 初始化电梯管理系统
        self.elevator_manager = ElevatorManager(num_elevators=5, floors=10)
        
        # 创建界面
        self.create_widgets()
        
        # 启动状态更新
        self.update_display()
    
    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="5")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 电梯显示区域 - 5部电梯并排显示
        elevators_frame = ttk.LabelFrame(main_frame, text="电梯群控系统 (5部协同工作)", padding="10")
        elevators_frame.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # 创建5部电梯的显示
        self.elevator_displays = []
        elevator_colors = ["red", "blue", "green", "orange", "purple"]
        
        for elevator_id in range(5):
            # 每部电梯的框架
            elevator_frame = ttk.LabelFrame(elevators_frame, text=f"电梯 {elevator_id + 1}", padding="5")
            elevator_frame.grid(row=0, column=elevator_id, padx=5, sticky=(tk.N))
            
            # 电梯井道
            shaft_displays = []
            for floor in range(10, 0, -1):  # 10楼到1楼
                floor_frame = ttk.Frame(elevator_frame)
                floor_frame.grid(row=10 - floor, column=0, pady=1)
                
                # 楼层标签 (只在第一部电梯显示)
                if elevator_id == 0:
                    floor_label = ttk.Label(floor_frame, text=f"{floor}F", width=4, 
                                          background="lightgray", borderwidth=1, relief="solid", font=("Arial", 8))
                else:
                    floor_label = ttk.Label(floor_frame, text="", width=4, 
                                          background="lightgray", borderwidth=1, relief="solid")
                floor_label.grid(row=0, column=0)
                
                # 电梯位置显示
                elevator_space = ttk.Label(floor_frame, text="", width=6,
                                         background="white", borderwidth=1, relief="solid", font=("Arial", 8))
                elevator_space.grid(row=0, column=1, padx=(1, 0))
                
                shaft_displays.append((floor_label, elevator_space, floor))
            
            # 电梯状态信息
            status_frame = ttk.Frame(elevator_frame)
            status_frame.grid(row=11, column=0, pady=(5, 0), sticky=tk.W)
            
            # 状态标签
            state_label = ttk.Label(status_frame, text="空闲", font=("Arial", 8), width=8)
            state_label.grid(row=0, column=0)
            
            direction_label = ttk.Label(status_frame, text="●", font=("Arial", 10), 
                                      foreground=elevator_colors[elevator_id])
            direction_label.grid(row=0, column=1)
            
            load_label = ttk.Label(status_frame, text="负载:0", font=("Arial", 8))
            load_label.grid(row=1, column=0, columnspan=2)
            
            self.elevator_displays.append({
                'shaft': shaft_displays,
                'state_label': state_label,
                'direction_label': direction_label,
                'load_label': load_label,
                'color': elevator_colors[elevator_id]
            })
        
        # 系统状态信息
        system_frame = ttk.LabelFrame(main_frame, text="系统状态", padding="10")
        system_frame.grid(row=0, column=3, sticky=(tk.N, tk.W), padx=(10, 0))
        
        ttk.Label(system_frame, text="活跃电梯:", font=("Arial", 10)).grid(row=0, column=0, sticky=tk.W)
        self.active_elevators_label = ttk.Label(system_frame, text="5", font=("Arial", 10, "bold"))
        self.active_elevators_label.grid(row=0, column=1, sticky=tk.W)
        
        ttk.Label(system_frame, text="总请求数:", font=("Arial", 10)).grid(row=1, column=0, sticky=tk.W, pady=(5, 0))
        self.total_requests_label = ttk.Label(system_frame, text="0", font=("Arial", 10))
        self.total_requests_label.grid(row=1, column=1, sticky=tk.W, pady=(5, 0))
        
        ttk.Label(system_frame, text="待处理:", font=("Arial", 10)).grid(row=2, column=0, sticky=tk.W, pady=(5, 0))
        self.pending_requests_label = ttk.Label(system_frame, text="0", font=("Arial", 10))
        self.pending_requests_label.grid(row=2, column=1, sticky=tk.W, pady=(5, 0))
        
        ttk.Label(system_frame, text="平均负载:", font=("Arial", 10)).grid(row=3, column=0, sticky=tk.W, pady=(5, 0))
        self.avg_load_label = ttk.Label(system_frame, text="0.0", font=("Arial", 10))
        self.avg_load_label.grid(row=3, column=1, sticky=tk.W, pady=(5, 0))
        
        # 控制面板
        control_frame = ttk.LabelFrame(main_frame, text="控制面板", padding="10")
        control_frame.grid(row=1, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 电梯内部按钮 - 为每部电梯创建一组按钮
        internal_frame = ttk.LabelFrame(control_frame, text="电梯内部按钮 (选择电梯后点击楼层)", padding="10")
        internal_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        # 电梯选择
        ttk.Label(internal_frame, text="选择电梯:").grid(row=0, column=0, sticky=tk.W)
        self.selected_elevator = tk.StringVar(value="1")
        elevator_combo = ttk.Combobox(internal_frame, textvariable=self.selected_elevator, 
                                    values=["1", "2", "3", "4", "5"], width=5, state="readonly")
        elevator_combo.grid(row=0, column=1, padx=(5, 20))
        
        # 楼层按钮
        for i in range(10):
            floor = i + 1
            btn = ttk.Button(internal_frame, text=f"{floor}F", width=4,
                           command=lambda f=floor: self.press_internal_button(f))
            btn.grid(row=1 + i//5, column=2 + i%5, padx=1, pady=1)
        
        # 楼层呼叫按钮
        external_frame = ttk.LabelFrame(control_frame, text="楼层呼叫按钮", padding="10")
        external_frame.grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        for i in range(10):
            floor = i + 1
            floor_frame = ttk.Frame(external_frame)
            floor_frame.grid(row=i//5, column=(i%5)*3, columnspan=3, sticky=tk.W, padx=2, pady=1)
            
            ttk.Label(floor_frame, text=f"{floor}F:", font=("Arial", 8)).grid(row=0, column=0, padx=(0, 2))
            
            if floor < 10:
                up_btn = ttk.Button(floor_frame, text="↑", width=2, 
                                  command=lambda f=floor: self.press_external_button(f, Direction.UP))
                up_btn.grid(row=0, column=1, padx=1)
            
            if floor > 1:
                down_btn = ttk.Button(floor_frame, text="↓", width=2,
                                    command=lambda f=floor: self.press_external_button(f, Direction.DOWN))
                down_btn.grid(row=0, column=2, padx=1)
        
        # 系统控制按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=4, pady=10)
        
        ttk.Button(button_frame, text="紧急停止全部", command=self.emergency_stop_all).grid(row=0, column=0, padx=5)
        ttk.Button(button_frame, text="恢复全部运行", command=self.resume_all).grid(row=0, column=1, padx=5)
        
        # 单个电梯控制
        ttk.Label(button_frame, text="单梯控制:").grid(row=0, column=2, padx=(20, 5))
        self.maintenance_elevator = tk.StringVar(value="1")
        maintenance_combo = ttk.Combobox(button_frame, textvariable=self.maintenance_elevator, 
                                       values=["1", "2", "3", "4", "5"], width=5, state="readonly")
        maintenance_combo.grid(row=0, column=3, padx=5)
        
        ttk.Button(button_frame, text="维护模式", 
                  command=lambda: self.set_maintenance_mode(True)).grid(row=0, column=4, padx=5)
        ttk.Button(button_frame, text="退出维护", 
                  command=lambda: self.set_maintenance_mode(False)).grid(row=0, column=5, padx=5)
    
    def press_internal_button(self, floor):
        """按下电梯内部按钮"""
        elevator_id = int(self.selected_elevator.get())
        if self.elevator_manager.add_internal_request(elevator_id, floor):
            print(f"电梯{elevator_id}内部请求: {floor}楼")
    
    def press_external_button(self, floor, direction):
        """按下楼层呼叫按钮"""
        if self.elevator_manager.add_external_request(floor, direction):
            print(f"外部请求: {floor}楼 {direction.value}")
    
    def emergency_stop_all(self):
        """紧急停止全部电梯"""
        self.elevator_manager.emergency_stop_all()
        print("所有电梯紧急停止！")
    
    def resume_all(self):
        """恢复全部电梯运行"""
        self.elevator_manager.resume_all()
        print("所有电梯恢复运行")
    
    def set_maintenance_mode(self, enabled):
        """设置电梯维护模式"""
        elevator_id = int(self.maintenance_elevator.get())
        self.elevator_manager.set_elevator_maintenance(elevator_id, enabled)
        status = "进入维护" if enabled else "退出维护"
        print(f"电梯{elevator_id} {status}模式")
    
    def update_display(self):
        """更新显示"""
        # 获取所有电梯状态
        elevator_statuses = self.elevator_manager.get_elevator_status()
        
        # 更新每部电梯的显示
        for i, status in enumerate(elevator_statuses):
            display = self.elevator_displays[i]
            
            # 更新电梯在井道中的位置
            for floor_label, elevator_space, floor in display['shaft']:
                if floor == status['floor']:
                    # 根据状态显示不同的图标
                    if status['state'] == "维护":
                        elevator_space.config(background="gray", text="🔧")
                    elif status['state'] == "开门":
                        elevator_space.config(background=display['color'], text="▣")
                    elif status['state'] in ["上行", "下行"]:
                        arrow = "↑" if status['direction'] == "上行" else "↓"
                        elevator_space.config(background=display['color'], text=arrow)
                    else:
                        elevator_space.config(background=display['color'], text="■")
                else:
                    elevator_space.config(background="white", text="")
            
            # 更新状态标签
            display['state_label'].config(text=status['state'])
            
            # 更新方向指示
            if status['direction'] == "上行":
                display['direction_label'].config(text="↑", foreground="green")
            elif status['direction'] == "下行":
                display['direction_label'].config(text="↓", foreground="orange")
            else:
                display['direction_label'].config(text="●", foreground=display['color'])
            
            # 更新负载信息
            load_text = f"负载:{status['load']}"
            if status['target_floors']:
                load_text += f"\n目标:{status['target_floors']}"
            display['load_label'].config(text=load_text)
        
        # 更新系统统计信息
        system_stats = self.elevator_manager.get_system_statistics()
        self.active_elevators_label.config(text=str(system_stats['active_elevators']))
        self.total_requests_label.config(text=str(system_stats['total_requests']))
        self.pending_requests_label.config(text=str(system_stats['pending_requests']))
        self.avg_load_label.config(text=f"{system_stats['average_load']:.1f}")
        
        # 每100ms更新一次
        self.root.after(100, self.update_display)

def main():
    root = tk.Tk()
    app = ElevatorGUI(root)
    
    # 设置窗口关闭事件
    def on_closing():
        print("正在安全关闭系统...")
        app.elevator_manager.stop()
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()
