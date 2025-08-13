#!/usr/bin/env python3
"""
Quick test runner for the AI Weather Application
"""
import subprocess
import sys
import os


def run_tests():
    """Run all tests with coverage reporting"""

    print("🧪 Running AI Weather Application Tests")
    print("=" * 50)

    # Check if pytest is available
    try:
        import pytest
    except ImportError:
        print("❌ pytest not found. Installing dependencies...")
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
            check=True)

    # Run tests
    test_commands = [
        # Run all tests
        [sys.executable, "-m", "pytest", "tests/", "-v"],

        # Run with coverage if available
        # [sys.executable, "-m", "pytest", "tests/", "--cov=weather_app", "--cov-report=html"]
    ]

    for cmd in test_commands:
        try:
            print(f"\n🔍 Running: {' '.join(cmd)}")
            result = subprocess.run(cmd, check=False)
            if result.returncode != 0:
                print(f"⚠️  Tests failed with return code {result.returncode}")
            else:
                print("✅ Tests passed!")
        except FileNotFoundError:
            print(f"❌ Command not found: {cmd[0]}")
        except KeyboardInterrupt:
            print("\n⚠️  Tests interrupted by user")
            break


def run_demo():
    """Run the demo application"""
    print("🤖 Running AI Weather Demo")
    print("=" * 30)

    try:
        subprocess.run([sys.executable, "main.py", "demo"], check=True)
    except KeyboardInterrupt:
        print("\n⚠️  Demo interrupted by user")
    except FileNotFoundError:
        print("❌ main.py not found")


def main():
    """Main function"""
    if len(sys.argv) > 1:
        if sys.argv[1] == "demo":
            run_demo()
        elif sys.argv[1] == "test":
            run_tests()
        else:
            print("Usage: python run.py [test|demo]")
    else:
        print("AI Weather Application Test Runner")
        print("=" * 40)
        print("Options:")
        print("  python run.py test  - Run all tests")
        print("  python run.py demo  - Run demo application")
        print("  python main.py      - Run interactive application")


if __name__ == "__main__":
    main()
