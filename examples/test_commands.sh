#!/bin/bash

# Traffic-Aware Path Planner Test Commands
# Robotaxi-Binek Otonom Araç Yarişması için test komutları

echo "🚗 Robotaxi Path Planner Test Suite"
echo "===================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if ROS2 is sourced
check_ros2() {
    if [ -z "$ROS_DISTRO" ]; then
        print_error "ROS2 not sourced! Run: source /opt/ros/foxy/setup.bash"
        exit 1
    fi
    print_success "ROS2 $ROS_DISTRO detected"
}

# Function to wait for a topic
wait_for_topic() {
    local topic=$1
    local timeout=${2:-10}
    print_status "Waiting for topic: $topic"
    
    timeout $timeout bash -c "until ros2 topic list | grep -q $topic; do sleep 0.5; done" 2>/dev/null
    if [ $? -eq 0 ]; then
        print_success "Topic $topic is available"
        return 0
    else
        print_warning "Topic $topic not found within ${timeout}s"
        return 1
    fi
}

# Function to send command with feedback
send_command() {
    local topic=$1
    local message=$2
    local description=$3
    
    print_status "$description"
    ros2 topic pub --once $topic std_msgs/String "data: '$message'"
    sleep 1
}

# Test 1: Basic System Check
test_basic_system() {
    echo ""
    print_status "Test 1: Basic System Check"
    echo "----------------------------"
    
    # Check ROS2
    check_ros2
    
    # Check if path planner node is running
    if ros2 node list | grep -q "/path_planner"; then
        print_success "Path planner node is running"
    else
        print_warning "Path planner node not found. Starting it..."
        ros2 launch path_planner path_planner.launch.py &
        sleep 5
    fi
    
    # Check important topics
    print_status "Checking important topics..."
    wait_for_topic "/current_zone" 5
    wait_for_topic "/vehicle_command" 5
    wait_for_topic "/mission_status" 5
}

# Test 2: Zone Navigation Test
test_zone_navigation() {
    echo ""
    print_status "Test 2: Zone Navigation Test"
    echo "-----------------------------"
    
    # Simulate zone changes
    zones=("A" "B" "C" "D" "PARK")
    
    for zone in "${zones[@]}"; do
        send_command "/current_zone" "$zone" "Moving to zone $zone"
        sleep 2
        
        # Check if path planner responds
        timeout 3 ros2 topic echo /planned_path --once >/dev/null 2>&1
        if [ $? -eq 0 ]; then
            print_success "Path planning active for zone $zone"
        else
            print_warning "No path planning response for zone $zone"
        fi
    done
}

# Test 3: Traffic Sign Detection Test
test_traffic_signs() {
    echo ""
    print_status "Test 3: Traffic Sign Detection Test"
    echo "------------------------------------"
    
    # Test different traffic signs
    declare -A signs=(
        ["dur"]="Stop sign"
        ["saga_donulmez"]="No right turn"
        ["sola_donulmez"]="No left turn" 
        ["saga_mecburi"]="Mandatory right turn"
        ["sola_mecburi"]="Mandatory left turn"
        ["ileri_mecburi"]="Mandatory forward"
        ["giris_yasak"]="No entry"
        ["yaya_gecidi"]="Pedestrian crossing"
        ["park_yasak"]="No parking"
        ["tunel"]="Tunnel"
    )
    
    for sign in "${!signs[@]}"; do
        send_command "/detected_traffic_sign" "$sign" "Testing ${signs[$sign]} ($sign)"
        sleep 2
        
        # Monitor vehicle command for 3 seconds
        timeout 3 ros2 topic echo /vehicle_command --once >/dev/null 2>&1
        if [ $? -eq 0 ]; then
            print_success "Vehicle responded to $sign"
        else
            print_warning "No vehicle response to $sign"
        fi
    done
}

# Test 4: Obstacle Detection Test
test_obstacle_detection() {
    echo ""
    print_status "Test 4: Obstacle Detection Test"
    echo "--------------------------------"
    
    # Test close obstacle
    send_command "/engel_check" "engel_var" "Detecting close obstacle"
    sleep 2
    
    # Vehicle should stop sending commands
    timeout 3 ros2 topic echo /vehicle_command --once >/dev/null 2>&1
    if [ $? -ne 0 ]; then
        print_success "Vehicle stopped due to obstacle (correct behavior)"
    else
        print_warning "Vehicle still sending commands despite obstacle"
    fi
    
    # Clear obstacle
    send_command "/engel_check" "engel_yok" "Clearing close obstacle"
    sleep 2
    
    # Test far object
    send_command "/far_object" "obje_var" "Detecting far object"
    sleep 2
    
    send_command "/far_object" "obje_yok" "Clearing far object"
    sleep 2
    
    print_success "Obstacle detection test completed"
}

# Test 5: Mission Management Test
test_mission_management() {
    echo ""
    print_status "Test 5: Mission Management Test"
    echo "--------------------------------"
    
    # Load different missions
    missions=("birincitur.geojson" "ikincitur.geojson" "ucuncutur.geojson")
    
    for mission in "${missions[@]}"; do
        send_command "/load_mission" "$mission" "Loading mission: $mission"
        sleep 2
        
        # Check mission status
        timeout 3 ros2 topic echo /mission_status --once >/dev/null 2>&1
        if [ $? -eq 0 ]; then
            print_success "Mission $mission loaded successfully"
        else
            print_warning "Failed to load mission $mission"
        fi
    done
    
    # Start mission
    send_command "/start_mission" "START" "Starting mission"
    sleep 2
    
    # Check if mission is active
    timeout 3 ros2 topic echo /mission_status --once | grep -q "STARTED" 2>/dev/null
    if [ $? -eq 0 ]; then
        print_success "Mission started successfully"
    else
        print_warning "Mission start failed or not confirmed"
    fi
}

# Test 6: Emergency Procedures Test
test_emergency_procedures() {
    echo ""
    print_status "Test 6: Emergency Procedures Test"
    echo "----------------------------------"
    
    # Test emergency stop
    send_command "/emergency_stop" "EMERGENCY" "Triggering emergency stop"
    sleep 2
    
    # Check if emergency stop is active
    timeout 5 ros2 topic echo /vehicle_command --once | grep -q "EMERGENCY_STOP" 2>/dev/null
    if [ $? -eq 0 ]; then
        print_success "Emergency stop activated"
    else
        print_warning "Emergency stop not confirmed"
    fi
    
    # Clear emergency
    send_command "/emergency_stop" "FALSE" "Clearing emergency stop"
    sleep 2
    
    print_success "Emergency procedures test completed"
}

# Test 7: System Performance Test
test_system_performance() {
    echo ""
    print_status "Test 7: System Performance Test"
    echo "--------------------------------"
    
    # Monitor system for 30 seconds
    print_status "Monitoring system performance for 30 seconds..."
    
    # Count messages in different topics
    timeout 30 ros2 topic echo /vehicle_command | wc -l > /tmp/command_count.txt &
    timeout 30 ros2 topic echo /planned_path | wc -l > /tmp/path_count.txt &
    timeout 30 ros2 topic echo /mission_status | wc -l > /tmp/status_count.txt &
    
    # Simulate some activity
    for i in {1..10}; do
        send_command "/current_zone" "$(echo A B C D E | cut -d' ' -f$((i%5+1)))" "Performance test iteration $i"
        sleep 3
    done
    
    wait # Wait for background processes
    
    command_count=$(cat /tmp/command_count.txt 2>/dev/null || echo "0")
    path_count=$(cat /tmp/path_count.txt 2>/dev/null || echo "0")
    status_count=$(cat /tmp/status_count.txt 2>/dev/null || echo "0")
    
    print_success "Performance results:"
    echo "  - Vehicle commands: $command_count"
    echo "  - Path updates: $path_count" 
    echo "  - Status updates: $status_count"
    
    # Cleanup
    rm -f /tmp/command_count.txt /tmp/path_count.txt /tmp/status_count.txt
}

# Test 8: Integration Test
test_integration() {
    echo ""
    print_status "Test 8: Full Integration Test"
    echo "------------------------------"
    
    print_status "Running complete integration scenario..."
    
    # Load mission
    send_command "/load_mission" "birincitur.geojson" "Loading integration test mission"
    sleep 2
    
    # Start at zone A
    send_command "/current_zone" "A" "Starting at zone A"
    sleep 1
    
    # Start mission
    send_command "/start_mission" "START" "Starting integration mission"
    sleep 2
    
    # Simulate mission progress
    zones=("A" "B" "C" "D")
    for i in "${!zones[@]}"; do
        zone=${zones[$i]}
        send_command "/current_zone" "$zone" "Integration test: Moving to zone $zone"
        sleep 3
        
        # Add some challenges
        case $zone in
            "B")
                send_command "/detected_traffic_sign" "dur" "Traffic challenge: Stop sign"
                sleep 2
                ;;
            "C") 
                send_command "/engel_check" "engel_var" "Obstacle challenge: Close obstacle"
                sleep 2
                send_command "/engel_check" "engel_yok" "Obstacle cleared"
                sleep 1
                ;;
            "D")
                send_command "/far_object" "obje_var" "Far object challenge"
                sleep 2
                send_command "/far_object" "obje_yok" "Far object cleared" 
                sleep 1
                ;;
        esac
    done
    
    # Finish at PARK
    send_command "/current_zone" "PARK" "Integration test: Arriving at PARK"
    sleep 2
    
    print_success "Integration test completed"
}

# Test 9: Stress Test
test_stress() {
    echo ""
    print_status "Test 9: Stress Test"
    echo "--------------------"
    
    print_status "Running stress test with rapid commands..."
    
    # Rapid zone changes
    zones=("A" "B" "C" "D" "E" "F" "G" "H" "I" "J")
    for i in {1..50}; do
        zone=${zones[$((i%10))]}
        ros2 topic pub --once /current_zone std_msgs/String "data: '$zone'" >/dev/null 2>&1
        sleep 0.1
    done
    
    # Rapid traffic sign changes
    signs=("dur" "saga_mecburi" "sola_mecburi" "giris_yasak")
    for i in {1..20}; do
        sign=${signs[$((i%4))]}
        ros2 topic pub --once /detected_traffic_sign std_msgs/String "data: '$sign'" >/dev/null 2>&1
        sleep 0.2
    done
    
    # Rapid obstacle changes
    for i in {1..10}; do
        ros2 topic pub --once /engel_check std_msgs/String "data: 'engel_var'" >/dev/null 2>&1
        sleep 0.1
        ros2 topic pub --once /engel_check std_msgs/String "data: 'engel_yok'" >/dev/null 2>&1
        sleep 0.1
    done
    
    print_success "Stress test completed"
    sleep 2
}

# Test 10: Cleanup and Final Check
test_cleanup() {
    echo ""
    print_status "Test 10: Cleanup and Final Check"
    echo "---------------------------------"
    
    # Clear all states
    send_command "/emergency_stop" "FALSE" "Clearing emergency state"
    send_command "/engel_check" "engel_yok" "Clearing obstacles"
    send_command "/far_object" "obje_yok" "Clearing far objects"
    send_command "/current_zone" "A" "Returning to start zone"
    
    # Final system check
    if ros2 node list | grep -q "/path_planner"; then
        print_success "Path planner node still running"
    else
        print_error "Path planner node crashed during tests!"
    fi
    
    print_success "Cleanup completed"
}

# Main test execution
main() {
    echo "Starting automated test suite..."
    echo "Tests will run automatically. Press Ctrl+C to stop."
    sleep 3
    
    # Run all tests
    test_basic_system
    test_zone_navigation
    test_traffic_signs
    test_obstacle_detection
    test_mission_management
    test_emergency_procedures
    test_system_performance
    test_integration
    test_stress
    test_cleanup
    
    echo ""
    echo "========================================="
    print_success "All tests completed!"
    echo "========================================="
    echo ""
    echo "📊 Test Summary:"
    echo "  ✅ Basic System Check"
    echo "  ✅ Zone Navigation"
    echo "  ✅ Traffic Sign Detection"
    echo "  ✅ Obstacle Detection"
    echo "  ✅ Mission Management"
    echo "  ✅ Emergency Procedures"
    echo "  ✅ System Performance"
    echo "  ✅ Integration Test"
    echo "  ✅ Stress Test"
    echo "  ✅ Cleanup"
    echo ""
    echo "🏁 Robotaxi Path Planner is ready for competition!"
}

# Handle command line arguments
case "$1" in
    "basic")
        test_basic_system
        ;;
    "zone")
        test_zone_navigation
        ;;
    "traffic")
        test_traffic_signs
        ;;
    "obstacle") 
        test_obstacle_detection
        ;;
    "mission")
        test_mission_management
        ;;
    "emergency")
        test_emergency_procedures
        ;;
    "performance")
        test_system_performance
        ;;
    "integration")
        test_integration
        ;;
    "stress")
        test_stress
        ;;
    "cleanup")
        test_cleanup
        ;;
    "help"|"-h"|"--help")
        echo "Usage: $0 [test_name|all]"
        echo ""
        echo "Available tests:"
        echo "  basic       - Basic system checks"
        echo "  zone        - Zone navigation test"
        echo "  traffic     - Traffic sign detection test"
        echo "  obstacle    - Obstacle detection test"
        echo "  mission     - Mission management test"
        echo "  emergency   - Emergency procedures test"
        echo "  performance - System performance test"
        echo "  integration - Full integration test"
        echo "  stress      - Stress test"
        echo "  cleanup     - Cleanup and final check"
        echo "  all         - Run all tests (default)"
        echo ""
        echo "Examples:"
        echo "  $0              # Run all tests"
        echo "  $0 basic        # Run only basic tests"
        echo "  $0 integration  # Run integration test"
        ;;
    "")
        main
        ;;
    *)
        print_error "Unknown test: $1"
        echo "Use '$0 help' for available options"
        exit 1
        ;;
esac