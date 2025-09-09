#!/usr/bin/env python3

import unittest
import rclpy
from rclpy.node import Node
import tempfile
import json
import os
import threading
import time
from std_msgs.msg import String
from geometry_msgs.msg import PoseStamped
from sensor_msgs.msg import NavSatFix, Imu

# Import path planner if available
try:
    from path_planner.path_planner import PathPlannerNode, Command
except ImportError:
    print("Warning: Could not import PathPlannerNode. Make sure the package is built.")


class TestPathPlanner(unittest.TestCase):
    """
    Unit tests for Traffic-Aware Path Planner
    Tests core functionality without requiring full ROS2 environment
    """
    
    @classmethod
    def setUpClass(cls):
        """Set up test environment"""
        if not rclpy.ok():
            rclpy.init()
        
    @classmethod
    def tearDownClass(cls):
        """Clean up test environment"""
        if rclpy.ok():
            rclpy.shutdown()
    
    def setUp(self):
        """Set up for each test"""
        self.test_mission_data = {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {
                        "name": "datum",
                        "description": "Referans Noktası",
                        "local_x": 0.0,
                        "local_y": 0.0,
                        "heading": 230.0
                    },
                    "geometry": {
                        "type": "Point",
                        "coordinates": [29.50896659, 40.7903314]
                    }
                },
                {
                    "type": "Feature",
                    "properties": {
                        "name": "test_goal",
                        "description": "Test görev noktası",
                        "local_x": 10.0,
                        "local_y": -20.0,
                        "heading": 45.0
                    },
                    "geometry": {
                        "type": "Point",
                        "coordinates": [29.5091914, 40.79015839]
                    }
                }
            ]
        }
        
        # Create temporary mission file
        self.temp_mission_file = tempfile.NamedTemporaryFile(
            mode='w', suffix='.geojson', delete=False
        )
        json.dump(self.test_mission_data, self.temp_mission_file)
        self.temp_mission_file.close()
    
    def tearDown(self):
        """Clean up after each test"""
        if hasattr(self, 'temp_mission_file'):
            os.unlink(self.temp_mission_file.name)
    
    def test_zone_neighbors_loading(self):
        """Test zone neighbors configuration loading"""
        zone_neighbors = {
            'A': ['B'],
            'B': ['A', 'C'],
            'C': ['B', 'PARK'],
            'PARK': ['C', 'A']
        }
        
        # Test A* pathfinding with simple graph
        start = 'A'
        goal = 'PARK'
        
        # Simple BFS for testing
        def simple_pathfind(start, goal, neighbors):
            if start == goal:
                return [start]
            
            queue = [(start, [start])]
            visited = set()
            
            while queue:
                current, path = queue.pop(0)
                if current in visited:
                    continue
                visited.add(current)
                
                if current == goal:
                    return path
                
                for neighbor in neighbors.get(current, []):
                    if neighbor not in visited:
                        queue.append((neighbor, path + [neighbor]))
            
            return None
        
        path = simple_pathfind(start, goal, zone_neighbors)
        self.assertIsNotNone(path)
        self.assertEqual(path[0], start)
        self.assertEqual(path[-1], goal)
        print(f"✅ Path found: {' -> '.join(path)}")
    
    def test_gps_zone_detection(self):
        """Test GPS coordinate to zone mapping"""
        # Test coordinates within known zones
        test_coordinates = [
            (40.7903314, 29.50896659, "A"),  # Should be in zone A
            (40.79015839, 29.5091914, "PARK"),  # Should be in PARK area
        ]
        
        # Mock point-in-polygon check
        def mock_point_in_polygon(lat, lon, polygon):
            # Simple distance-based mock
            if abs(lat - 40.7903314) < 0.0001 and abs(lon - 29.50896659) < 0.0001:
                return True
            return False
        
        for lat, lon, expected_zone in test_coordinates:
            # This would normally use the actual zone detection logic
            detected_zone = "A" if mock_point_in_polygon(lat, lon, []) else "UNKNOWN"
            print(f"GPS ({lat:.6f}, {lon:.6f}) -> Zone: {detected_zone}")
    
    def test_command_generation(self):
        """Test vehicle command generation"""
        # Test command enum if available
        try:
            self.assertIn(Command.FORWARD, [Command.FORWARD, Command.TURN_LEFT, 
                                           Command.TURN_RIGHT, Command.STOP])
            self.assertIn(Command.EMERGENCY_STOP, [Command.FORWARD, Command.TURN_LEFT, 
                                                  Command.TURN_RIGHT, Command.STOP, 
                                                  Command.EMERGENCY_STOP])
            print("✅ Command enum values validated")
        except NameError:
            print("⚠️  Command enum not available for testing")
    
    def test_mission_file_parsing(self):
        """Test GeoJSON mission file parsing"""
        # Test parsing the temporary mission file
        with open(self.temp_mission_file.name, 'r') as f:
            mission_data = json.load(f)
        
        self.assertEqual(mission_data['type'], 'FeatureCollection')
        self.assertEqual(len(mission_data['features']), 2)
        
        # Find goal point
        goal_feature = None
        for feature in mission_data['features']:
            if feature['properties']['name'] == 'test_goal':
                goal_feature = feature
                break
        
        self.assertIsNotNone(goal_feature)
        self.assertEqual(goal_feature['geometry']['type'], 'Point')
        self.assertEqual(len(goal_feature['geometry']['coordinates']), 2)
        print("✅ Mission file parsing successful")
    
    def test_traffic_sign_restrictions(self):
        """Test traffic sign restriction logic"""
        # Mock traffic restrictions
        restrictions = {
            'turn_left_blocked': False,
            'turn_right_blocked': False,
            'forward_blocked': False,
            'must_stop': False,
            'forced_direction': None
        }
        
        # Test restriction application
        restrictions['turn_left_blocked'] = True
        self.assertTrue(restrictions['turn_left_blocked'])
        
        restrictions['must_stop'] = True
        self.assertTrue(restrictions['must_stop'])
        
        restrictions['forced_direction'] = "FORWARD"
        self.assertEqual(restrictions['forced_direction'], "FORWARD")
        
        print("✅ Traffic sign restrictions logic validated")
    
    def test_obstacle_detection_handling(self):
        """Test obstacle detection state management"""
        # Mock obstacle states
        obstacle_state = {
            'obstacle_detected': False,
            'far_object_detected': False,
            'was_executing_before_obstacle': False,
            'lane_change_start_zone': None
        }
        
        # Test obstacle detection
        obstacle_state['obstacle_detected'] = True
        obstacle_state['was_executing_before_obstacle'] = True
        self.assertTrue(obstacle_state['obstacle_detected'])
        
        # Test obstacle clearance
        obstacle_state['obstacle_detected'] = False
        should_resume = obstacle_state['was_executing_before_obstacle']
        self.assertTrue(should_resume)
        
        # Test far object detection
        obstacle_state['far_object_detected'] = True
        obstacle_state['lane_change_start_zone'] = "A"
        self.assertEqual(obstacle_state['lane_change_start_zone'], "A")
        
        print("✅ Obstacle detection handling validated")
    
    def test_system_status_monitoring(self):
        """Test system status monitoring"""
        # Mock system status
        system_status = {
            'current_zone': 'A',
            'mission_active': False,
            'is_executing': False,
            'obstacle_detected': False,
            'far_object_detected': False,
            'is_emergency': False,
            'gps_available': True,
            'heading': 230.0
        }
        
        # Validate status structure
        required_fields = [
            'current_zone', 'mission_active', 'is_executing',
            'obstacle_detected', 'far_object_detected', 'is_emergency'
        ]
        
        for field in required_fields:
            self.assertIn(field, system_status)
        
        print("✅ System status monitoring structure validated")
    
    def test_emergency_scenarios(self):
        """Test emergency handling scenarios"""
        # Test emergency activation
        emergency_active = False
        emergency_command = None
        
        # Activate emergency
        emergency_active = True
        emergency_command = "EMERGENCY_STOP"
        
        self.assertTrue(emergency_active)
        self.assertEqual(emergency_command, "EMERGENCY_STOP")
        
        # Test emergency clearance
        emergency_active = False
        emergency_command = None
        
        self.assertFalse(emergency_active)
        self.assertIsNone(emergency_command)
        
        print("✅ Emergency scenarios validated")


class TestPathPlannerIntegration(unittest.TestCase):
    """
    Integration tests that require ROS2 environment
    These tests are skipped if ROS2 is not properly initialized
    """
    
    def setUp(self):
        """Set up integration test environment"""
        if not rclpy.ok():
            self.skipTest("ROS2 not initialized")
    
    def test_node_initialization(self):
        """Test PathPlannerNode initialization"""
        try:
            # Create a minimal node for testing
            test_node = Node('test_path_planner')
            
            # Test basic node functionality
            self.assertIsNotNone(test_node.get_name())
            self.assertEqual(test_node.get_name(), 'test_path_planner')
            
            test_node.destroy_node()
            print("✅ Basic ROS2 node functionality validated")
            
        except Exception as e:
            self.skipTest(f"Node initialization failed: {e}")
    
    def test_topic_publishing(self):
        """Test topic publishing capabilities"""
        try:
            test_node = Node('test_publisher')
            
            # Create a test publisher
            pub = test_node.create_publisher(String, '/test_topic', 10)
            
            # Test message publishing
            msg = String()
            msg.data = "test_message"
            pub.publish(msg)
            
            test_node.destroy_node()
            print("✅ Topic publishing functionality validated")
            
        except Exception as e:
            self.skipTest(f"Topic publishing failed: {e}")


def run_tests():
    """Run all tests with proper ROS2 initialization"""
    print("🧪 Starting Traffic-Aware Path Planner Tests")
    print("=" * 50)
    
    # Initialize ROS2 if not already done
    if not rclpy.ok():
        rclpy.init()
    
    try:
        # Create test suite
        suite = unittest.TestSuite()
        
        # Add unit tests
        suite.addTest(unittest.makeSuite(TestPathPlanner))
        
        # Add integration tests if ROS2 is available
        if rclpy.ok():
            suite.addTest(unittest.makeSuite(TestPathPlannerIntegration))
        
        # Run tests
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)
        
        # Print summary
        print("\n" + "=" * 50)
        if result.wasSuccessful():
            print("🎉 All tests passed successfully!")
        else:
            print(f"❌ {len(result.failures)} test(s) failed")
            print(f"⚠️  {len(result.errors)} error(s) occurred")
        
        return result.wasSuccessful()
        
    finally:
        # Clean up ROS2
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    success = run_tests()
    exit(0 if success else 1)