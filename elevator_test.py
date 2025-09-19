#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
电梯系统测试脚本
用于验证电梯系统的各种功能和场景
"""

import unittest
import time
import threading
from elevator_system import Elevator, Direction, ElevatorState

class TestElevator(unittest.TestCase):
    
    def setUp(self):
        """设置测试环境"""
        self.elevator = Elevator(floors=10)
        self.elevator.move_time = 0.1  # 加快测试速度
        self.elevator.door_open_time = 0.2
    
    def tearDown(self):
        """清理测试环境"""
        self.elevator.stop()
    
    def test_internal_request(self):
        """测试内部请求功能"""
        print("\n测试1: 内部请求功能")
        
        # 测试有效楼层请求
        result = self.elevator.add_internal_request(5)
        self.assertTrue(result)
        self.assertIn(5, self.elevator.target_floors)
        print("✓ 有效楼层请求添加成功")
        
        # 测试无效楼层请求
        result = self.elevator.add_internal_request(15)  # 超出范围
        self.assertFalse(result)
        self.assertNotIn(15, self.elevator.target_floors)
        print("✓ 无效楼层请求被正确拒绝")
        
        result = self.elevator.add_internal_request(0)   # 小于最小楼层
        self.assertFalse(result)
        print("✓ 楼层边界检查正常")
    
    def test_external_request(self):
        """测试外部请求功能"""
        print("\n测试2: 外部请求功能")
        
        # 测试上行请求
        result = self.elevator.add_external_request(3, Direction.UP)
        self.assertTrue(result)
        self.assertIn(3, self.elevator.up_requests)
        print("✓ 上行请求添加成功")
        
        # 测试下行请求
        result = self.elevator.add_external_request(7, Direction.DOWN)
        self.assertTrue(result)
        self.assertIn(7, self.elevator.down_requests)
        print("✓ 下行请求添加成功")
        
        # 测试无效请求
        result = self.elevator.add_external_request(20, Direction.UP)
        self.assertFalse(result)
        print("✓ 无效外部请求被正确拒绝")
    
    def test_next_floor_calculation(self):
        """测试下一楼层计算（SCAN算法）"""
        print("\n测试3: SCAN算法测试")
        
        self.elevator.current_floor = 5
        self.elevator.direction = Direction.UP
        
        # 添加一些请求
        self.elevator.add_internal_request(8)
        self.elevator.add_external_request(3, Direction.UP)
        self.elevator.add_external_request(9, Direction.DOWN)
        
        # 应该选择最近的上行楼层
        next_floor = self.elevator.get_next_floor()
        self.assertEqual(next_floor, 8)
        print("✓ SCAN算法正确选择上行方向最近楼层")
        
        # 移除上行请求，测试方向切换
        self.elevator.target_floors.remove(8)
        next_floor = self.elevator.get_next_floor()
        self.assertIn(next_floor, [3, 9])  # 应该选择剩余请求之一
        print("✓ 方向切换逻辑正常")
    
    def test_stop_condition(self):
        """测试停靠条件"""
        print("\n测试4: 停靠条件测试")
        
        self.elevator.current_floor = 5
        self.elevator.direction = Direction.UP
        
        # 设置请求
        self.elevator.add_internal_request(6)
        self.elevator.add_external_request(6, Direction.UP)
        self.elevator.add_external_request(6, Direction.DOWN)
        
        # 测试应该停靠的情况
        should_stop = self.elevator.should_stop_at_floor(6)
        self.assertTrue(should_stop)
        print("✓ 目标楼层停靠条件正确")
        
        # 测试不应该停靠的情况
        should_stop = self.elevator.should_stop_at_floor(7)
        self.assertFalse(should_stop)
        print("✓ 非目标楼层停靠条件正确")
        
        # 测试方向一致的外部请求
        self.elevator.direction = Direction.UP
        should_stop = self.elevator.should_stop_at_floor(6)
        self.assertTrue(should_stop)
        print("✓ 同向外部请求停靠条件正确")
    
    def test_request_removal(self):
        """测试请求移除"""
        print("\n测试5: 请求移除测试")
        
        # 添加各种请求
        self.elevator.add_internal_request(5)
        self.elevator.add_external_request(5, Direction.UP)
        self.elevator.add_external_request(5, Direction.DOWN)
        
        # 确认请求已添加
        self.assertIn(5, self.elevator.target_floors)
        self.assertIn(5, self.elevator.up_requests)
        self.assertIn(5, self.elevator.down_requests)
        
        # 移除请求
        self.elevator.remove_requests(5)
        
        # 确认请求已移除
        self.assertNotIn(5, self.elevator.target_floors)
        self.assertNotIn(5, self.elevator.up_requests)
        self.assertNotIn(5, self.elevator.down_requests)
        print("✓ 请求移除功能正常")
    
    def test_elevator_movement(self):
        """测试电梯移动"""
        print("\n测试6: 电梯移动测试")
        
        initial_floor = self.elevator.current_floor
        target_floor = 5
        
        # 启动电梯运行线程
        elevator_thread = threading.Thread(target=self.elevator.run, daemon=True)
        elevator_thread.start()
        
        # 添加请求
        self.elevator.add_internal_request(target_floor)
        
        # 等待电梯移动
        start_time = time.time()
        while self.elevator.current_floor != target_floor and time.time() - start_time < 5:
            time.sleep(0.1)
        
        self.assertEqual(self.elevator.current_floor, target_floor)
        print(f"✓ 电梯从{initial_floor}楼移动到{target_floor}楼成功")
        
        # 停止电梯
        self.elevator.stop()
    
    def test_multiple_requests(self):
        """测试多个请求的处理"""
        print("\n测试7: 多请求处理测试")
        
        # 启动电梯
        elevator_thread = threading.Thread(target=self.elevator.run, daemon=True)
        elevator_thread.start()
        
        # 添加多个请求
        requests = [3, 7, 2, 9, 5]
        for floor in requests:
            self.elevator.add_internal_request(floor)
        
        print(f"添加请求: {requests}")
        
        # 等待所有请求处理完成
        start_time = time.time()
        while (self.elevator.target_floors or 
               self.elevator.up_requests or 
               self.elevator.down_requests) and time.time() - start_time < 10:
            time.sleep(0.1)
        
        # 检查所有请求是否已处理
        self.assertEqual(len(self.elevator.target_floors), 0)
        print("✓ 多个请求处理完成")
        
        # 停止电梯
        self.elevator.stop()

def run_interactive_demo():
    """运行交互式演示"""
    print("\n" + "="*50)
    print("电梯系统交互式演示")
    print("="*50)
    
    elevator = Elevator(floors=10)
    elevator.move_time = 0.5  # 稍慢一些以便观察
    elevator.door_open_time = 1
    
    # 启动电梯运行线程
    elevator_thread = threading.Thread(target=elevator.run, daemon=True)
    elevator_thread.start()
    
    def print_status():
        """打印电梯状态"""
        print(f"\n当前状态: {elevator.current_floor}楼 - {elevator.state.value} - {elevator.direction.value}")
        if elevator.target_floors:
            print(f"目标楼层: {sorted(elevator.target_floors)}")
        if elevator.up_requests:
            print(f"上行请求: {sorted(elevator.up_requests)}")
        if elevator.down_requests:
            print(f"下行请求: {sorted(elevator.down_requests)}")
    
    # 演示场景1: 简单上行
    print("\n场景1: 简单上行请求")
    elevator.add_internal_request(5)
    print("添加内部请求: 5楼")
    
    for i in range(30):  # 等待3秒
        print_status()
        time.sleep(0.1)
        if not elevator.target_floors and elevator.state == ElevatorState.IDLE:
            break
    
    # 演示场景2: 多层请求
    print("\n场景2: 多层请求")
    requests = [8, 3, 6, 2]
    for floor in requests:
        elevator.add_internal_request(floor)
        print(f"添加内部请求: {floor}楼")
    
    for i in range(100):  # 等待10秒
        print_status()
        time.sleep(0.1)
        if not elevator.target_floors and elevator.state == ElevatorState.IDLE:
            break
    
    # 演示场景3: 混合请求
    print("\n场景3: 混合内外部请求")
    elevator.add_internal_request(9)
    elevator.add_external_request(4, Direction.UP)
    elevator.add_external_request(7, Direction.DOWN)
    print("添加请求: 内部9楼, 外部4楼上行, 外部7楼下行")
    
    for i in range(150):  # 等待15秒
        print_status()
        time.sleep(0.1)
        if (not elevator.target_floors and 
            not elevator.up_requests and 
            not elevator.down_requests and 
            elevator.state == ElevatorState.IDLE):
            break
    
    print("\n演示结束")
    elevator.stop()

if __name__ == "__main__":
    print("电梯系统测试程序")
    print("1. 运行单元测试")
    print("2. 运行交互式演示")
    
    choice = input("\n请选择 (1/2): ").strip()
    
    if choice == "1":
        # 运行单元测试
        unittest.main(argv=[''], verbosity=2, exit=False)
    elif choice == "2":
        # 运行交互式演示
        run_interactive_demo()
    else:
        print("无效选择，运行单元测试...")
        unittest.main(argv=[''], verbosity=2, exit=False)
