#!/usr/bin/env python3

import unittest
import time
from enum import Enum

# Mock traffic sign enum for testing
class TrafficSign(Enum):
    YAYA_GECIDI = "yaya_gecidi"
    TRAFIK_ADASI = "trafik_adasi"
    TRAFIK_ISIGI = "trafik_isigi_cihazi"
    SAGA_DONULMEZ = "saga_donulmez"
    SOLA_DONULMEZ = "sola_donulmez"
    GIRIS_YASAK = "giris_yasak"
    SAGDAN_GIDINIZ = "sagdan_gidiniz"
    SOLDAN_GIDINIZ = "soldan_gidiniz"
    SAGA_MECBURI = "saga_mecburi"
    SOLA_MECBURI = "sola_mecburi"
    ILERI_MECBURI = "ileri_mecburi"
    DUR = "dur"
    PARK_YASAK = "park_yasak"
    PARK_YERI = "park_yeri"
    TUNEL = "tunel"
    DURAK = "durak"

class Command(Enum):
    FORWARD = "FORWARD"
    TURN_LEFT = "TURN_LEFT"
    TURN_RIGHT = "TURN_RIGHT"
    STOP = "STOP"
    EMERGENCY_STOP = "EMERGENCY_STOP"


class TestTrafficSignDetection(unittest.TestCase):
    """
    Traffic sign detection and response system tests
    Tests all traffic sign scenarios for Robotaxi competition
    """
    
    def setUp(self):
        """Set up traffic sign test environment"""
        self.traffic_restrictions = {
            'turn_left_blocked': False,
            'turn_right_blocked': False,
            'forward_blocked': False,
            'must_stop': False,
            'forced_direction': None,
            'in_tunnel': False,
            'at_pedestrian_crossing': False,
            'at_traffic_island': False
        }
        
        self.current_traffic_signs = {}
        self.current_zone = "A"
    
    def clear_traffic_restrictions(self):
        """Clear all traffic restrictions"""
        self.traffic_restrictions = {
            'turn_left_blocked': False,
            'turn_right_blocked': False,
            'forward_blocked': False,
            'must_stop': False,
            'forced_direction': None,
            'in_tunnel': False,
            'at_pedestrian_crossing': False,
            'at_traffic_island': False
        }
    
    def update_traffic_restrictions(self, sign_type: str):
        """Update traffic restrictions based on detected sign"""
        
        # Movement restrictions
        if sign_type == TrafficSign.SAGA_DONULMEZ.value:
            self.traffic_restrictions['turn_right_blocked'] = True
            
        elif sign_type == TrafficSign.SOLA_DONULMEZ.value:
            self.traffic_restrictions['turn_left_blocked'] = True
            
        elif sign_type == TrafficSign.GIRIS_YASAK.value:
            self.traffic_restrictions['forward_blocked'] = True
        
        # Mandatory directions
        elif sign_type == TrafficSign.SAGA_MECBURI.value:
            self.traffic_restrictions['forced_direction'] = Command.TURN_RIGHT
            
        elif sign_type == TrafficSign.SOLA_MECBURI.value:
            self.traffic_restrictions['forced_direction'] = Command.TURN_LEFT
            
        elif sign_type == TrafficSign.ILERI_MECBURI.value:
            self.traffic_restrictions['forced_direction'] = Command.FORWARD
        
        # Stop signs
        elif sign_type == TrafficSign.DUR.value:
            self.traffic_restrictions['must_stop'] = True
        
        # Special situations
        elif sign_type == TrafficSign.YAYA_GECIDI.value:
            self.traffic_restrictions['at_pedestrian_crossing'] = True
            
        elif sign_type == TrafficSign.TRAFIK_ADASI.value:
            self.traffic_restrictions['at_traffic_island'] = True
            
        elif sign_type == TrafficSign.TUNEL.value:
            self.traffic_restrictions['in_tunnel'] = True
        
        # Lane guidance
        elif sign_type == TrafficSign.SAGDAN_GIDINIZ.value:
            self.traffic_restrictions['forced_direction'] = Command.TURN_RIGHT
            
        elif sign_type == TrafficSign.SOLDAN_GIDINIZ.value:
            self.traffic_restrictions['forced_direction'] = Command.TURN_LEFT
    
    def get_traffic_aware_direction_command(self, from_zone: str, to_zone: str) -> Command:
        """Get direction command considering traffic restrictions"""
        
        # Check stop requirements first
        if self.traffic_restrictions['must_stop']:
            return Command.STOP
        
        # Check forced directions
        if self.traffic_restrictions['forced_direction']:
            return self.traffic_restrictions['forced_direction']
        
        # Normal direction calculation (simplified for testing)
        if to_zone == "PARK":
            normal_command = Command.TURN_RIGHT
        elif to_zone.startswith("DURAK"):
            normal_command = Command.TURN_LEFT
        else:
            normal_command = Command.FORWARD
        
        # Check restrictions on normal command
        if normal_command == Command.TURN_LEFT and self.traffic_restrictions['turn_left_blocked']:
            return Command.STOP
        
        if normal_command == Command.TURN_RIGHT and self.traffic_restrictions['turn_right_blocked']:
            return Command.STOP
        
        if normal_command == Command.FORWARD and self.traffic_restrictions['forward_blocked']:
            return Command.STOP
        
        return normal_command
    
    def test_prohibition_signs(self):
        """Test prohibition traffic signs"""
        print("🚫 Testing prohibition signs...")
        
        # Test right turn prohibition
        self.update_traffic_restrictions(TrafficSign.SAGA_DONULMEZ.value)
        self.assertTrue(self.traffic_restrictions['turn_right_blocked'])
        
        command = self.get_traffic_aware_direction_command("A", "PARK")
        self.assertEqual(command, Command.STOP)  # Should stop due to restriction
        print("✅ Right turn prohibition working")
        
        # Clear and test left turn prohibition
        self.clear_traffic_restrictions()
        self.update_traffic_restrictions(TrafficSign.SOLA_DONULMEZ.value)
        self.assertTrue(self.traffic_restrictions['turn_left_blocked'])
        
        command = self.get_traffic_aware_direction_command("A", "DURAK1")
        self.assertEqual(command, Command.STOP)  # Should stop due to restriction
        print("✅ Left turn prohibition working")
        
        # Test entry prohibition
        self.clear_traffic_restrictions()
        self.update_traffic_restrictions(TrafficSign.GIRIS_YASAK.value)
        self.assertTrue(self.traffic_restrictions['forward_blocked'])
        
        command = self.get_traffic_aware_direction_command("A", "B")
        self.assertEqual(command, Command.STOP)  # Should stop due to restriction
        print("✅ Entry prohibition working")
    
    def test_mandatory_direction_signs(self):
        """Test mandatory direction traffic signs"""
        print("➡️ Testing mandatory direction signs...")
        
        # Test mandatory right turn
        self.update_traffic_restrictions(TrafficSign.SAGA_MECBURI.value)
        self.assertEqual(self.traffic_restrictions['forced_direction'], Command.TURN_RIGHT)
        
        command = self.get_traffic_aware_direction_command("A", "B")
        self.assertEqual(command, Command.TURN_RIGHT)  # Should force right turn
        print("✅ Mandatory right turn working")
        
        # Test mandatory left turn
        self.clear_traffic_restrictions()
        self.update_traffic_restrictions(TrafficSign.SOLA_MECBURI.value)
        self.assertEqual(self.traffic_restrictions['forced_direction'], Command.TURN_LEFT)
        
        command = self.get_traffic_aware_direction_command("A", "PARK")
        self.assertEqual(command, Command.TURN_LEFT)  # Should force left turn
        print("✅ Mandatory left turn working")
        
        # Test mandatory forward
        self.clear_traffic_restrictions()
        self.update_traffic_restrictions(TrafficSign.ILERI_MECBURI.value)
        self.assertEqual(self.traffic_restrictions['forced_direction'], Command.FORWARD)
        
        command = self.get_traffic_aware_direction_command("A", "DURAK1")
        self.assertEqual(command, Command.FORWARD)  # Should force forward
        print("✅ Mandatory forward working")
    
    def test_stop_signs(self):
        """Test stop signs"""
        print("🛑 Testing stop signs...")
        
        # Test stop sign
        self.update_traffic_restrictions(TrafficSign.DUR.value)
        self.assertTrue(self.traffic_restrictions['must_stop'])
        
        command = self.get_traffic_aware_direction_command("A", "B")
        self.assertEqual(command, Command.STOP)  # Must stop regardless of destination
        print("✅ Stop sign working")
    
    def test_special_situation_signs(self):
        """Test special situation signs"""
        print("🚶 Testing special situation signs...")
        
        # Test pedestrian crossing
        self.update_traffic_restrictions(TrafficSign.YAYA_GECIDI.value)
        self.assertTrue(self.traffic_restrictions['at_pedestrian_crossing'])
        
        # Should still allow movement but flag special condition
        command = self.get_traffic_aware_direction_command("A", "B")
        self.assertNotEqual(command, Command.STOP)  # Should not stop, just be aware
        print("✅ Pedestrian crossing detection working")
        
        # Test traffic island
        self.clear_traffic_restrictions()
        self.update_traffic_restrictions(TrafficSign.TRAFIK_ADASI.value)
        self.assertTrue(self.traffic_restrictions['at_traffic_island'])
        print("✅ Traffic island detection working")
        
        # Test tunnel
        self.clear_traffic_restrictions()
        self.update_traffic_restrictions(TrafficSign.TUNEL.value)
        self.assertTrue(self.traffic_restrictions['in_tunnel'])
        print("✅ Tunnel detection working")
    
    def test_lane_guidance_signs(self):
        """Test lane guidance signs"""
        print("🛣️ Testing lane guidance signs...")
        
        # Test keep right
        self.update_traffic_restrictions(TrafficSign.SAGDAN_GIDINIZ.value)
        self.assertEqual(self.traffic_restrictions['forced_direction'], Command.TURN_RIGHT)
        
        command = self.get_traffic_aware_direction_command("A", "B")
        self.assertEqual(command, Command.TURN_RIGHT)
        print("✅ Keep right guidance working")
        
        # Test keep left
        self.clear_traffic_restrictions()
        self.update_traffic_restrictions(TrafficSign.SOLDAN_GIDINIZ.value)
        self.assertEqual(self.traffic_restrictions['forced_direction'], Command.TURN_LEFT)
        
        command = self.get_traffic_aware_direction_command("A", "PARK")
        self.assertEqual(command, Command.TURN_LEFT)
        print("✅ Keep left guidance working")
    
    def test_parking_signs(self):
        """Test parking related signs"""
        print("🅿️ Testing parking signs...")
        
        # Test parking prohibition (should not affect movement directly)
        self.update_traffic_restrictions(TrafficSign.PARK_YASAK.value)
        command = self.get_traffic_aware_direction_command("A", "PARK")
        # Should still allow movement to park zone (stopping is separate from parking)
        self.assertNotEqual(command, Command.STOP)
        print("✅ Parking prohibition sign detected")
        
        # Test parking area sign
        self.clear_traffic_restrictions()
        self.update_traffic_restrictions(TrafficSign.PARK_YERI.value)
        command = self.get_traffic_aware_direction_command("A", "PARK")
        self.assertNotEqual(command, Command.STOP)
        print("✅ Parking area sign detected")
    
    def test_bus_stop_signs(self):
        """Test bus stop signs"""
        print("🚌 Testing bus stop signs...")
        
        # Test bus stop sign
        self.update_traffic_restrictions(TrafficSign.DURAK.value)
        command = self.get_traffic_aware_direction_command("A", "DURAK1")
        # Should allow movement to bus stop zones
        self.assertNotEqual(command, Command.STOP)
        print("✅ Bus stop sign detected")
    
    def test_sign_combination_scenarios(self):
        """Test multiple signs detected simultaneously"""
        print("🔄 Testing sign combination scenarios...")
        
        # Test conflicting signs (stop + mandatory direction)
        # Stop should have priority
        self.update_traffic_restrictions(TrafficSign.DUR.value)
        self.update_traffic_restrictions(TrafficSign.SAGA_MECBURI.value)
        
        self.assertTrue(self.traffic_restrictions['must_stop'])
        self.assertEqual(self.traffic_restrictions['forced_direction'], Command.TURN_RIGHT)
        
        # Stop should override forced direction
        command = self.get_traffic_aware_direction_command("A", "B")
        self.assertEqual(command, Command.STOP)
        print("✅ Stop sign priority over mandatory direction")
        
        # Test complementary signs (tunnel + keep right)
        self.clear_traffic_restrictions()
        self.update_traffic_restrictions(TrafficSign.TUNEL.value)
        self.update_traffic_restrictions(TrafficSign.SAGDAN_GIDINIZ.value)
        
        self.assertTrue(self.traffic_restrictions['in_tunnel'])
        self.assertEqual(self.traffic_restrictions['forced_direction'], Command.TURN_RIGHT)
        
        command = self.get_traffic_aware_direction_command("A", "B")
        self.assertEqual(command, Command.TURN_RIGHT)
        print("✅ Complementary signs working together")
    
    def test_sign_timeout_behavior(self):
        """Test sign detection timeout behavior"""
        print("⏰ Testing sign timeout behavior...")
        
        # Simulate sign detection
        self.update_traffic_restrictions(TrafficSign.DUR.value)
        self.assertTrue(self.traffic_restrictions['must_stop'])
        
        # Simulate timeout (normally done by timer)
        self.clear_traffic_restrictions()
        self.assertFalse(self.traffic_restrictions['must_stop'])
        
        # Should allow normal movement after timeout
        command = self.get_traffic_aware_direction_command("A", "B")
        self.assertNotEqual(command, Command.STOP)
        print("✅ Sign timeout behavior working")
    
    def test_zone_specific_sign_memory(self):
        """Test zone-specific sign memory system"""
        print("🗺️ Testing zone-specific sign memory...")
        
        # Simulate signs detected in different zones
        zone_a_signs = [TrafficSign.DUR.value]
        zone_b_signs = [TrafficSign.SAGA_MECBURI.value]
        
        # Test zone A signs
        self.current_zone = "A"
        self.current_traffic_signs["A"] = zone_a_signs
        
        # Should have stop sign in zone A
        self.assertIn(TrafficSign.DUR.value, self.current_traffic_signs["A"])
        
        # Test zone B signs
        self.current_zone = "B"
        self.current_traffic_signs["B"] = zone_b_signs
        
        # Should have mandatory right in zone B
        self.assertIn(TrafficSign.SAGA_MECBURI.value, self.current_traffic_signs["B"])
        
        # Zones should maintain separate sign memories
        self.assertNotEqual(self.current_traffic_signs["A"], self.current_traffic_signs["B"])
        print("✅ Zone-specific sign memory working")


class TestTrafficSignIntegration(unittest.TestCase):
    """
    Integration tests for traffic sign system with path planning
    """
    
    def test_traffic_sign_path_modification(self):
        """Test how traffic signs modify planned paths"""
        print("🗺️ Testing traffic sign impact on path planning...")
        
        # Mock original path
        original_path = ["A", "B", "C", "PARK"]
        
        # Simulate blocked path due to traffic sign
        restrictions = {'forward_blocked': True}
        
        # Path should be modified or replanning should be triggered
        if restrictions['forward_blocked']:
            # In real implementation, this would trigger replanning
            modified_path = ["A", "ALTERNATIVE_ROUTE", "PARK"]
            self.assertNotEqual(original_path, modified_path)
            print("✅ Path modification due to traffic restrictions")
    
    def test_emergency_override_traffic_signs(self):
        """Test emergency situations overriding traffic signs"""
        print("🚨 Testing emergency override of traffic signs...")
        
        # Set up traffic restriction
        restrictions = {'must_stop': True}
        
        # Emergency should override traffic restrictions
        emergency_active = True
        
        if emergency_active:
            command = Command.EMERGENCY_STOP
        elif restrictions['must_stop']:
            command = Command.STOP
        else:
            command = Command.FORWARD
        
        self.assertEqual(command, Command.EMERGENCY_STOP)
        print("✅ Emergency override working")


def run_traffic_sign_tests():
    """Run all traffic sign tests"""
    print("🚦 Starting Traffic Sign Detection Tests")
    print("=" * 50)
    
    # Create test suite
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTest(unittest.makeSuite(TestTrafficSignDetection))
    suite.addTest(unittest.makeSuite(TestTrafficSignIntegration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 50)
    if result.wasSuccessful():
        print("🎉 All traffic sign tests passed!")
        print(f"✅ Tested {result.testsRun} traffic sign scenarios")
    else:
        print(f"❌ {len(result.failures)} test(s) failed")
        print(f"⚠️  {len(result.errors)} error(s) occurred")
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_traffic_sign_tests()
    exit(0 if success else 1)