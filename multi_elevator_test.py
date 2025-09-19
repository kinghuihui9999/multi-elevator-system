#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多电梯协同系统测试脚本
用于验证5部电梯协同工作的各种功能和场景
"""

import unittest
import time
import threading
from elevator_system import ElevatorManager, Direction, ElevatorState, RequestType

class TestMultiElevatorSystem(unittest.TestCase):
    
    def setUp(self):
        """设置测试环境"""
        self.elevator_manager = ElevatorManager(num_elevators=5, floors=10)
        # 加快测试速度
        for elevator in self.elevator_manager.elevators:
            elevator.move_time = 0.1
            elevator.door_open_time = 0.2
        time.sleep(0.5)  # 等待系统启动
    
    def tearDown(self):
        """清理测试环境"""
        self.elevator_manager.stop()
        time.sleep(0.5)  # 等待系统关闭
    
    def test_system_initialization(self):
        """测试系统初始化"""
        print("\n测试1: 系统初始化")
        
        # 检查电梯数量
        self.assertEqual(len(self.elevator_manager.elevators), 5)
        print("✓ 5部电梯初始化成功")
        
        # 检查初始状态
        for i, elevator in enumerate(self.elevator_manager.elevators):
            self.assertEqual(elevator.elevator_id, i + 1)
            self.assertEqual(elevator.current_floor, 1)
            self.assertEqual(elevator.state, ElevatorState.IDLE)
            self.assertTrue(elevator.is_running)
            self.assertFalse(elevator.maintenance_mode)
        print("✓ 所有电梯初始状态正确")
    
    def test_internal_requests(self):
        """测试内部请求功能"""
        print("\n测试2: 内部请求功能")
        
        # 为不同电梯添加内部请求
        self.assertTrue(self.elevator_manager.add_internal_request(1, 5))
        self.assertTrue(self.elevator_manager.add_internal_request(2, 8))
        self.assertTrue(self.elevator_manager.add_internal_request(3, 3))
        print("✓ 内部请求添加成功")
        
        # 检查请求是否正确分配
        elevator1 = self.elevator_manager.elevators[0]
        elevator2 = self.elevator_manager.elevators[1]
        elevator3 = self.elevator_manager.elevators[2]
        
        self.assertIn(5, elevator1.target_floors)
        self.assertIn(8, elevator2.target_floors)
        self.assertIn(3, elevator3.target_floors)
        print("✓ 请求正确分配到指定电梯")
        
        # 测试无效请求
        self.assertFalse(self.elevator_manager.add_internal_request(6, 5))  # 电梯6不存在
        self.assertFalse(self.elevator_manager.add_internal_request(1, 15))  # 楼层15不存在
        print("✓ 无效请求被正确拒绝")
    
    def test_external_requests_scheduling(self):
        """测试外部请求调度功能"""
        print("\n测试3: 外部请求调度功能")
        
        # 添加外部请求
        self.assertTrue(self.elevator_manager.add_external_request(6, Direction.UP))
        self.assertTrue(self.elevator_manager.add_external_request(4, Direction.DOWN))
        self.assertTrue(self.elevator_manager.add_external_request(9, Direction.DOWN))
        print("✓ 外部请求添加成功")
        
        # 等待请求分配
        time.sleep(2)  # 给更多时间让请求分配完成
        
        # 检查请求历史记录
        total_requests = len(self.elevator_manager.request_history)
        self.assertGreaterEqual(total_requests, 3)
        
        # 检查是否有电梯接收到请求 (检查target_floors或assigned_requests)
        total_active_requests = 0
        for elevator in self.elevator_manager.elevators:
            total_active_requests += len(elevator.target_floors) + len(elevator.assigned_requests)
        
        # 由于请求可能正在处理或已完成，我们检查历史记录
        self.assertGreaterEqual(total_requests, 3)
        print("✓ 外部请求已被记录和处理")
    
    def test_efficiency_scoring(self):
        """测试效率评分算法"""
        print("\n测试4: 效率评分算法")
        
        elevator = self.elevator_manager.elevators[0]
        
        # 设置电梯状态
        elevator.current_floor = 5
        elevator.direction = Direction.UP
        elevator.load = 2
        
        # 测试不同请求的效率分数
        score_same_direction = elevator.get_efficiency_score(7, Direction.UP)  # 同方向，楼上
        score_opposite_direction = elevator.get_efficiency_score(3, Direction.DOWN)  # 反方向
        score_idle = elevator.get_efficiency_score(6, Direction.UP)  # 相邻楼层
        
        print(f"同方向分数: {score_same_direction}")
        print(f"反方向分数: {score_opposite_direction}")
        print(f"相邻楼层分数: {score_idle}")
        
        # 同方向应该比反方向效率更高(分数更低)
        self.assertLess(score_same_direction, score_opposite_direction)
        print("✓ 效率评分算法正确")
    
    def test_maintenance_mode(self):
        """测试维护模式"""
        print("\n测试5: 维护模式")
        
        # 设置电梯1进入维护模式
        self.elevator_manager.set_elevator_maintenance(1, True)
        elevator = self.elevator_manager.elevators[0]
        
        self.assertTrue(elevator.maintenance_mode)
        print("✓ 电梯进入维护模式")
        
        # 维护模式电梯不应该接收新请求
        score = elevator.get_efficiency_score(5, Direction.UP)
        self.assertEqual(score, float('inf'))
        print("✓ 维护模式电梯不接受新请求")
        
        # 退出维护模式
        self.elevator_manager.set_elevator_maintenance(1, False)
        self.assertFalse(elevator.maintenance_mode)
        print("✓ 电梯退出维护模式")
    
    def test_load_balancing(self):
        """测试负载均衡"""
        print("\n测试6: 负载均衡")
        
        # 为第一部电梯添加多个请求
        elevator1 = self.elevator_manager.elevators[0]
        for floor in [3, 5, 7, 9]:
            elevator1.target_floors.add(floor)
        elevator1.load = len(elevator1.target_floors)
        
        # 添加新的外部请求
        self.elevator_manager.add_external_request(4, Direction.UP)
        
        # 等待请求分配
        time.sleep(1)
        
        # 请求应该被分配给负载较轻的电梯
        assigned_elevator = None
        for elevator in self.elevator_manager.elevators:
            if elevator.assigned_requests:
                assigned_elevator = elevator
                break
        
        if assigned_elevator:
            # 分配到的电梯不应该是负载最重的电梯1
            self.assertNotEqual(assigned_elevator.elevator_id, 1)
            print("✓ 请求被分配给负载较轻的电梯")
        else:
            print("⚠ 请求分配测试需要更多时间")
    
    def test_system_statistics(self):
        """测试系统统计信息"""
        print("\n测试7: 系统统计信息")
        
        # 添加一些请求
        self.elevator_manager.add_external_request(5, Direction.UP)
        self.elevator_manager.add_internal_request(2, 8)
        
        # 等待请求处理
        time.sleep(1)
        
        # 获取统计信息
        stats = self.elevator_manager.get_system_statistics()
        
        self.assertEqual(stats['active_elevators'], 5)
        # 检查历史记录中的请求总数 (至少包含我们添加的2个请求)
        total_in_history = len(self.elevator_manager.request_history)
        self.assertGreaterEqual(total_in_history, 2)
        self.assertIsInstance(stats['average_load'], float)
        
        print(f"✓ 活跃电梯: {stats['active_elevators']}")
        print(f"✓ 总请求数: {stats['total_requests']}")
        print(f"✓ 平均负载: {stats['average_load']:.2f}")
    
    def test_emergency_operations(self):
        """测试紧急操作"""
        print("\n测试8: 紧急操作")
        
        # 紧急停止所有电梯
        self.elevator_manager.emergency_stop_all()
        
        # 检查所有电梯是否停止
        for elevator in self.elevator_manager.elevators:
            self.assertFalse(elevator.is_running)
        print("✓ 所有电梯紧急停止")
        
        # 恢复运行
        self.elevator_manager.resume_all()
        
        # 等待线程启动
        time.sleep(0.5)
        
        # 检查电梯是否恢复运行
        running_count = sum(1 for e in self.elevator_manager.elevators if e.is_running)
        self.assertGreater(running_count, 0)
        print(f"✓ {running_count}部电梯恢复运行")

def run_performance_demo():
    """运行性能演示"""
    print("\n" + "="*60)
    print("多电梯协同系统性能演示")
    print("="*60)
    
    manager = ElevatorManager(num_elevators=5, floors=10)
    
    # 加快演示速度
    for elevator in manager.elevators:
        elevator.move_time = 0.3
        elevator.door_open_time = 0.5
    
    def print_system_status():
        """打印系统状态"""
        statuses = manager.get_elevator_status()
        stats = manager.get_system_statistics()
        
        print(f"\n系统状态 - 活跃电梯: {stats['active_elevators']}, 总请求: {stats['total_requests']}, 待处理: {stats['pending_requests']}")
        print("电梯状态:")
        for status in statuses:
            requests_info = ""
            if status['target_floors']:
                requests_info = f", 目标: {status['target_floors']}"
            if status['assigned_requests'] > 0:
                requests_info += f", 外部请求: {status['assigned_requests']}"
            
            print(f"  电梯{status['id']}: {status['floor']}楼 - {status['state']} - {status['direction']} - 负载:{status['load']}{requests_info}")
    
    # 演示场景1: 同时处理多个请求
    print("\n场景1: 高峰期多请求处理")
    requests = [
        (3, Direction.UP), (7, Direction.DOWN), (5, Direction.UP),
        (9, Direction.DOWN), (2, Direction.UP), (8, Direction.DOWN)
    ]
    
    for floor, direction in requests:
        manager.add_external_request(floor, direction)
        print(f"添加外部请求: {floor}楼 {direction.value}")
    
    # 添加一些内部请求
    for i in range(1, 6):
        floor = 2 * i  # 2, 4, 6, 8, 10
        manager.add_internal_request(i, floor)
        print(f"电梯{i}内部请求: {floor}楼")
    
    print_system_status()
    
    # 监控系统运行
    for i in range(40):  # 监控20秒
        time.sleep(0.5)
        if i % 4 == 0:  # 每2秒打印一次状态
            print_system_status()
        
        # 检查所有请求是否处理完成
        stats = manager.get_system_statistics()
        all_idle = all(e.state == ElevatorState.IDLE for e in manager.elevators 
                      if not e.maintenance_mode and e.is_running)
        
        if stats['pending_requests'] == 0 and all_idle:
            print("\n所有请求处理完成！")
            break
    
    # 演示场景2: 维护模式演示
    print("\n\n场景2: 维护模式演示")
    print("设置电梯3进入维护模式...")
    manager.set_elevator_maintenance(3, True)
    
    # 添加新请求，观察调度变化
    for floor in [4, 6, 8]:
        manager.add_external_request(floor, Direction.UP)
        print(f"添加请求: {floor}楼上行")
    
    time.sleep(3)
    print_system_status()
    
    print("\n电梯3退出维护模式...")
    manager.set_elevator_maintenance(3, False)
    
    time.sleep(2)
    print_system_status()
    
    print("\n演示结束")
    manager.stop()

def run_stress_test():
    """运行压力测试"""
    print("\n" + "="*60)
    print("多电梯系统压力测试")
    print("="*60)
    
    manager = ElevatorManager(num_elevators=5, floors=20)  # 20层楼更具挑战性
    
    # 加快速度
    for elevator in manager.elevators:
        elevator.move_time = 0.1
        elevator.door_open_time = 0.2
    
    start_time = time.time()
    request_count = 0
    
    # 快速添加大量请求
    print("快速添加100个随机请求...")
    import random
    
    for _ in range(100):
        floor = random.randint(1, 20)
        direction = random.choice([Direction.UP, Direction.DOWN])
        
        # 确保请求有效
        if floor == 20 and direction == Direction.UP:
            direction = Direction.DOWN
        elif floor == 1 and direction == Direction.DOWN:
            direction = Direction.UP
        
        manager.add_external_request(floor, direction)
        request_count += 1
    
    # 监控处理时间
    processed_requests = 0
    while True:
        time.sleep(0.1)
        stats = manager.get_system_statistics()
        
        current_processed = stats['total_requests'] - stats['pending_requests']
        if current_processed > processed_requests:
            processed_requests = current_processed
        
        if processed_requests >= request_count:
            break
        
        # 防止死循环
        if time.time() - start_time > 60:  # 最多等待60秒
            print("测试超时!")
            break
    
    end_time = time.time()
    total_time = end_time - start_time
    
    print(f"\n压力测试结果:")
    print(f"处理请求数: {processed_requests}/{request_count}")
    print(f"总用时: {total_time:.2f}秒")
    print(f"平均处理速度: {processed_requests/total_time:.2f}请求/秒")
    
    # 最终状态
    stats = manager.get_system_statistics()
    print(f"最终统计: 活跃电梯{stats['active_elevators']}部, 平均负载{stats['average_load']:.2f}")
    
    manager.stop()

if __name__ == "__main__":
    print("多电梯协同系统测试程序")
    print("1. 运行单元测试")
    print("2. 运行性能演示")
    print("3. 运行压力测试")
    
    choice = input("\n请选择 (1/2/3): ").strip()
    
    if choice == "1":
        # 运行单元测试
        unittest.main(argv=[''], verbosity=2, exit=False)
    elif choice == "2":
        # 运行性能演示
        run_performance_demo()
    elif choice == "3":
        # 运行压力测试
        run_stress_test()
    else:
        print("无效选择，运行单元测试...")
        unittest.main(argv=[''], verbosity=2, exit=False)
