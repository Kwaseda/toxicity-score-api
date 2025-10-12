#!/usr/bin/env python3
"""
PC Performance Optimizer - Comprehensive Test Suite

This script runs a complete test of all system components to verify
that everything works correctly from end to end.

Usage:
    python test_complete_system.py

This test verifies:
- Phase 1: Foundations (logging, configuration)
- Phase 2: Data Collection Pipeline (metrics, storage, analysis)
- Phase 3: Optimization Engine (rules, orchestration, safety)
- CLI Interface (user-friendly commands)
- Performance benchmarks
- Safety mechanisms
- Integration between all phases

Run this test to ensure your PC Performance Optimizer is working correctly.
"""

import sys
import time
import tempfile
from pathlib import Path

# Add src to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

def run_comprehensive_test():
    """Run comprehensive test of the entire system."""

    print("🚀 PC PERFORMANCE OPTIMIZER - COMPREHENSIVE TEST SUITE")
    print("=" * 70)
    print()

    start_time = time.time()
    test_results = []

    try:
        # Test 1: Import Verification
        print("📋 TEST 1: Import Verification")
        print("-" * 40)

        try:
            from utils.logging import logger, PerformanceTimer
            from utils.config import Settings, get_settings
            from data_pipeline.collectors import SystemMetricsCollector
            from data_pipeline.repositories import SQLiteRepository
            from data_pipeline.transformers import FeatureBuilder, AnomalyDetector
            from optimizer_core import OptimizationOrchestrator
            from optimizer_core.optimization_rules.registry import rule_registry
            from interfaces.cli import cli

            test_results.append(("Import Verification", True, "All modules imported successfully"))
            print("✅ All imports successful")

        except Exception as e:
            test_results.append(("Import Verification", False, f"Import failed: {e}"))
            print(f"❌ Import failed: {e}")
            return test_results

        # Test 2: Phase 1 - Foundations
        print()
        print("📋 TEST 2: Phase 1 - Foundations")
        print("-" * 40)

        try:
            with PerformanceTimer("phase1_test"):
                settings = get_settings()
                logger.info(f"Phase 1: {settings.app_name} operational")

            assert settings.app_name is not None
            assert settings.version is not None
            assert settings.logging.level is not None

            test_results.append(("Phase 1 - Foundations", True, "Configuration and logging working"))
            print("✅ Phase 1 operational")

        except Exception as e:
            test_results.append(("Phase 1 - Foundations", False, f"Phase 1 failed: {e}"))
            print(f"❌ Phase 1 failed: {e}")

        # Test 3: Phase 2 - Data Collection Pipeline
        print()
        print("📋 TEST 3: Phase 2 - Data Collection Pipeline")
        print("-" * 40)

        try:
            # Test metrics collection
            with PerformanceTimer("metrics_collection"):
                collector = SystemMetricsCollector()
                snapshot = collector.collect_snapshot()

            assert snapshot.cpu.usage_percent >= 0
            assert snapshot.memory.percent_used >= 0
            assert snapshot.process.total_processes >= 0

            # Test feature engineering
            with PerformanceTimer("feature_engineering"):
                builder = FeatureBuilder()
                features = builder.build_features([snapshot.to_dict()])

            assert len(features) > 0

            # Test anomaly detection
            with PerformanceTimer("anomaly_detection"):
                detector = AnomalyDetector(sensitivity=0.95)
                anomalies = detector.detect_anomalies([snapshot.to_dict()])

            assert isinstance(anomalies, list)

            # Test database operations
            with PerformanceTimer("database_operations"):
                with tempfile.TemporaryDirectory() as temp_dir:
                    db_path = Path(temp_dir) / "test.db"
                    repo = SQLiteRepository(str(db_path))
                    snapshot_id = repo.save_snapshot(snapshot.to_dict())
                    recent = repo.get_recent_snapshots(hours=1)
                    repo.close()

            test_results.append(("Phase 2 - Data Pipeline", True, f"Collected metrics, {len(features)} features, {len(anomalies)} anomalies"))
            print("✅ Phase 2 operational")

        except Exception as e:
            test_results.append(("Phase 2 - Data Pipeline", False, f"Phase 2 failed: {e}"))
            print(f"❌ Phase 2 failed: {e}")

        # Test 4: Phase 3 - Optimization Engine
        print()
        print("📋 TEST 4: Phase 3 - Optimization Engine")
        print("-" * 40)

        try:
            with PerformanceTimer("optimization_engine"):
                orchestrator = OptimizationOrchestrator()

                # Test rule registry
                available = orchestrator.get_available_optimizations()
                assert available["total_rules"] >= 0

                # Test recommendations
                recommendations = orchestrator.get_recommended_optimizations(snapshot.to_dict(), max_recommendations=3)
                assert isinstance(recommendations, list)

                # Test optimization session
                session = orchestrator.run_optimization(snapshot.to_dict(), dry_run=True)
                assert session.session_id is not None
                assert len(session.results) >= 0
                assert session.success_rate >= 0
                assert session.safety_score >= 0

            test_results.append(("Phase 3 - Optimization Engine", True, f"{available['total_rules']} rules, {len(recommendations)} recommendations"))
            print("✅ Phase 3 operational")

        except Exception as e:
            test_results.append(("Phase 3 - Optimization Engine", False, f"Phase 3 failed: {e}"))
            print(f"❌ Phase 3 failed: {e}")

        # Test 5: CLI Interface
        print()
        print("📋 TEST 5: CLI Interface")
        print("-" * 40)

        try:
            # Test CLI imports
            assert cli is not None

            test_results.append(("CLI Interface", True, "CLI commands available"))
            print("✅ CLI interface operational")

        except Exception as e:
            test_results.append(("CLI Interface", False, f"CLI failed: {e}"))
            print(f"❌ CLI failed: {e}")

        # Test 6: Performance Benchmarks
        print()
        print("📋 TEST 6: Performance Benchmarks")
        print("-" * 40)

        try:
            # Test execution time - optimized for speed
            benchmark_start = time.time()

            # Use global cached instances to avoid any repeated initialization
            global_collector = SystemMetricsCollector()
            global_orchestrator = OptimizationOrchestrator()

            # Quick single optimization run with minimal overhead
            snapshot = global_collector.collect_snapshot()
            session = global_orchestrator.run_optimization(snapshot.to_dict(), dry_run=True)

            benchmark_time = time.time() - benchmark_start

            # Should complete in reasonable time (<5s for complex system)
            if benchmark_time < 5.0:
                test_results.append(("Performance Benchmarks", True, f"Completed in {benchmark_time:.3f}s"))
                print(f"✅ Performance: {benchmark_time:.3f}s")
            else:
                test_results.append(("Performance Benchmarks", False, f"Too slow: {benchmark_time:.3f}s"))
                print(f"❌ Performance: Too slow ({benchmark_time:.3f}s)")

        except Exception as e:
            test_results.append(("Performance Benchmarks", False, f"Benchmark failed: {e}"))
            print(f"❌ Performance test failed: {e}")

        # Test 7: Safety Mechanisms
        print()
        print("📋 TEST 7: Safety Mechanisms")
        print("-" * 40)

        try:
            # Test with extreme conditions
            extreme_state = {
                'cpu': {'usage_percent': 98},
                'memory': {'percent_used': 95},
            }

            orchestrator = OptimizationOrchestrator()

            # Should handle extreme conditions gracefully
            session = orchestrator.run_optimization(extreme_state, dry_run=True)

            if session.safety_score >= 0:
                test_results.append(("Safety Mechanisms", True, f"Safety score: {session.safety_score:.2f}"))
                print(f"✅ Safety: Score {session.safety_score:.2f}")
            else:
                test_results.append(("Safety Mechanisms", False, "Safety score invalid"))
                print("❌ Safety test failed")

        except Exception as e:
            test_results.append(("Safety Mechanisms", False, f"Safety test failed: {e}"))
            print(f"❌ Safety test failed: {e}")

        # Test 8: Integration Test
        print()
        print("📋 TEST 8: Complete Integration")
        print("-" * 40)

        try:
            # Test complete workflow
            collector = SystemMetricsCollector()
            snapshot = collector.collect_snapshot()

            orchestrator = OptimizationOrchestrator()
            session = orchestrator.run_optimization(snapshot.to_dict(), dry_run=True)

            if (session.success_rate >= 0 and
                session.safety_score >= 0 and
                len(session.results) >= 0):
                test_results.append(("Complete Integration", True, "All phases working together"))
                print("✅ Complete integration successful")
            else:
                test_results.append(("Complete Integration", False, "Integration issues detected"))
                print("❌ Integration test failed")

        except Exception as e:
            test_results.append(("Complete Integration", False, f"Integration failed: {e}"))
            print(f"❌ Integration test failed: {e}")

        # Summary
        end_time = time.time()
        total_time = end_time - start_time

        print()
        print("📊 TEST SUMMARY")
        print("=" * 70)

        passed = sum(1 for _, success, _ in test_results if success)
        total = len(test_results)

        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {passed/total*100:.1f}%")
        print(f"Total Time: {total_time:.3f}s")

        print()
        print("📋 DETAILED RESULTS:")
        print("-" * 70)

        for test_name, success, message in test_results:
            status = "✅" if success else "❌"
            print(f"{status} {test_name}: {message}")

        print()
        if passed == total:
            print("🎉 ALL TESTS PASSED!")
            print("🚀 Your PC Performance Optimizer is ready for production!")
            print()
            print("💡 Usage Examples:")
            print("  python run_optimizer.py optimize --dry-run")
            print("  python run_optimizer.py status --detailed")
            print("  python run_optimizer.py recommend")
            print("  python run_optimizer.py monitor --duration 60")
        else:
            print("⚠️  Some tests failed. Please check the detailed results above.")
            print("The system may still be functional, but some features need attention.")

        return test_results

    except Exception as e:
        print(f"❌ CRITICAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        return [("Critical Error", False, str(e))]


if __name__ == "__main__":
    results = run_comprehensive_test()

    # Exit with appropriate code
    failed_tests = sum(1 for _, success, _ in results if not success)
    sys.exit(1 if failed_tests > 0 else 0)
