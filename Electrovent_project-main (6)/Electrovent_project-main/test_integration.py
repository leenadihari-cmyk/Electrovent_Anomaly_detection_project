#!/usr/bin/env python3
"""Test the integration between frontend and backend"""

import sys
import json
from database.motor_db_service import (
    init_motor_db, seed_motors, seed_readings, seed_anomalies, seed_alerts,
    get_all_motors, get_dashboard_stats, get_all_alerts
)

def test_motor_db():
    """Test motor database initialization and data"""
    print("✓ Testing motor database...")
    
    # Initialize
    init_motor_db()
    seed_motors()
    seed_readings()
    seed_anomalies()
    seed_alerts()
    
    # Test queries
    motors = get_all_motors()
    print(f"  ✓ Got {len(motors)} motors")
    
    stats = get_dashboard_stats()
    print(f"  ✓ Dashboard stats: {json.dumps(stats)}")
    
    alerts = get_all_alerts()
    print(f"  ✓ Got {len(alerts)} alerts")
    
    return True

def test_imports():
    """Test that all imports work"""
    print("✓ Testing imports...")
    try:
        from app import create_app
        print("  ✓ app.create_app imported")
        
        app = create_app()
        print("  ✓ Flask app created")
        
        # Check blueprints are registered
        blueprints = list(app.blueprints.keys())
        print(f"  ✓ Registered blueprints: {', '.join(blueprints)}")
        
        if 'motors' in blueprints:
            print("  ✓ Motors blueprint registered")
        else:
            print("  ✗ Motors blueprint NOT registered!")
            return False
            
        return True
    except Exception as e:
        print(f"  ✗ Import error: {e}")
        return False

def main():
    try:
        print("\n=== Frontend-Backend Integration Test ===\n")
        
        if not test_imports():
            sys.exit(1)
        
        print()
        
        if not test_motor_db():
            sys.exit(1)
        
        print("\n✓ All tests passed!\n")
        
    except Exception as e:
        print(f"\n✗ Test failed: {e}\n")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
