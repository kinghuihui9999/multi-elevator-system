#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
电梯智能调度演示
展示用户按楼层按钮后的自动分配过程
"""

from elevator_system import ElevatorManager, Direction
import time

def demo_smart_dispatching():
    """演示智能调度功能"""
    print("🏢 多电梯智能调度演示")
    print("=" * 50)
    
    # 创建5部电梯系统
    manager = ElevatorManager(num_elevators=5, floors=10)
    
    # 加快演示速度
    for elevator in manager.elevators:
        elevator.move_time = 0.5
        elevator.door_open_time = 0.8
    
    time.sleep(1)  # 等待系统启动
    
    def print_elevator_positions():
        """显示当前电梯位置"""
        statuses = manager.get_elevator_status()
        print("\n📍 当前电梯位置:")
        for status in statuses:
            state_emoji = {"空闲": "🟢", "上行": "🔵", "下行": "🟡", "开门": "🟠"}.get(status['state'], "⚪")
            print(f"   电梯{status['id']}: {status['floor']}楼 {state_emoji} {status['state']} (负载:{status['load']})")
    
    print_elevator_positions()
    
    # 模拟用户在不同楼层按按钮的场景
    scenarios = [
        {"floor": 3, "direction": Direction.UP, "description": "🏃 3楼有人要上行"},
        {"floor": 8, "direction": Direction.DOWN, "description": "🏃 8楼有人要下行"},
        {"floor": 5, "direction": Direction.UP, "description": "🏃 5楼有人要上行"},
        {"floor": 7, "direction": Direction.DOWN, "description": "🏃 7楼有人要下行"},
        {"floor": 2, "direction": Direction.UP, "description": "🏃 2楼有人要上行"}
    ]
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n🎯 场景 {i}: {scenario['description']}")
        
        # 用户按按钮
        print(f"   用户在{scenario['floor']}楼按下{scenario['direction'].value}按钮...")
        manager.add_external_request(scenario['floor'], scenario['direction'])
        
        # 等待系统分配
        time.sleep(1)
        
        # 显示分配结果
        assigned_elevators = []
        for elevator in manager.elevators:
            for request in elevator.assigned_requests:
                if request.floor == scenario['floor']:
                    assigned_elevators.append(elevator.elevator_id)
        
        if assigned_elevators:
            print(f"   ✅ 系统自动分配电梯{assigned_elevators[0]}前往{scenario['floor']}楼")
        else:
            print(f"   ⚠️  请求可能已被处理或正在处理中")
        
        print_elevator_positions()
        
        # 给电梯一些时间移动
        time.sleep(2)
    
    print("\n⏳ 等待所有电梯完成任务...")
    
    # 监控系统直到所有请求处理完成
    for _ in range(20):  # 最多等待20秒
        stats = manager.get_system_statistics()
        all_idle = all(e.state.value in ["空闲", "维护"] for e in manager.elevators)
        
        if stats['pending_requests'] == 0 and all_idle:
            print("✅ 所有请求处理完成！")
            break
        
        time.sleep(1)
    else:
        print("⚠️  演示时间结束")
    
    print_elevator_positions()
    
    # 显示最终统计
    stats = manager.get_system_statistics()
    print(f"\n📊 最终统计:")
    print(f"   总处理请求: {stats['total_requests']}")
    print(f"   活跃电梯数: {stats['active_elevators']}")
    print(f"   平均负载: {stats['average_load']:.2f}")
    
    manager.stop()
    print("\n🎉 演示结束！")

if __name__ == "__main__":
    demo_smart_dispatching()
