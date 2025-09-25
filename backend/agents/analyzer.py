import time
import statistics
from typing import List, Dict, Any

class AnalyzerAgent:
    """
    AnalyzerAgent validates test results and performs cross-agent analysis.
    Handles repeatability checks, result validation, and report generation.
    """
    
    def __init__(self):
        self.validation_thresholds = {
            "min_execution_time": 0.1,
            "max_execution_time": 30.0,
            "min_success_rate": 0.5,
            "max_error_rate": 0.5
        }
    
    def validate_and_analyze(self, execution_results: Dict[str, Any]) -> Dict[str, Any]:
        """Validate execution results and generate comprehensive analysis."""
        
        test_results = execution_results.get("test_results", [])
        orchestration_summary = execution_results.get("orchestration_summary", {})
        
        analysis_start = time.time()
        
        # Perform various analyses
        validation_results = self._validate_results(test_results)
        repeatability_analysis = self._analyze_repeatability(test_results)
        cross_agent_validation = self._cross_agent_validation(test_results)
        performance_analysis = self._analyze_performance(test_results)
        quality_metrics = self._calculate_quality_metrics(test_results)
        
        # Generate final report
        final_report = {
            "analysis_metadata": {
                "analysis_timestamp": time.time(),
                "analysis_duration": time.time() - analysis_start,
                "analyzer_version": "1.0.0"
            },
            "execution_summary": orchestration_summary,
            "validation_results": validation_results,
            "repeatability_analysis": repeatability_analysis,
            "cross_agent_validation": cross_agent_validation,
            "performance_analysis": performance_analysis,
            "quality_metrics": quality_metrics,
            "recommendations": self._generate_recommendations(test_results, validation_results),
            "triage_notes": self._generate_triage_notes(test_results, validation_results)
        }
        
        return final_report
    
    def _validate_results(self, test_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Validate individual test results for consistency and completeness."""
        
        validation_issues = []
        valid_results = 0
        
        for result in test_results:
            issues = []
            
            # Check required fields
            required_fields = ["test_id", "status", "execution_time"]
            for field in required_fields:
                if field not in result:
                    issues.append(f"Missing required field: {field}")
            
            # Validate execution time
            exec_time = result.get("execution_time", 0)
            if exec_time < self.validation_thresholds["min_execution_time"]:
                issues.append(f"Execution time too short: {exec_time}s")
            elif exec_time > self.validation_thresholds["max_execution_time"]:
                issues.append(f"Execution time too long: {exec_time}s")
            
            # Validate status
            valid_statuses = ["passed", "failed", "skipped"]
            if result.get("status") not in valid_statuses:
                issues.append(f"Invalid status: {result.get('status')}")
            
            # Check for artifacts
            if not result.get("artifacts"):
                issues.append("No artifacts captured")
            
            if issues:
                validation_issues.append({
                    "test_id": result.get("test_id"),
                    "issues": issues
                })
            else:
                valid_results += 1
        
        return {
            "total_tests_validated": len(test_results),
            "valid_results": valid_results,
            "validation_issues": validation_issues,
            "validation_score": valid_results / len(test_results) if test_results else 0
        }
    
    def _analyze_repeatability(self, test_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze result repeatability and consistency."""
        
        # Group results by test type/category
        category_results = {}
        for result in test_results:
            # Simulate categorization based on test_id patterns
            category = f"category_{(result.get('test_id', 0) - 1) // 3 + 1}"
            if category not in category_results:
                category_results[category] = []
            category_results[category].append(result)
        
        repeatability_scores = {}
        for category, results in category_results.items():
            if len(results) > 1:
                # Calculate consistency metrics
                execution_times = [r.get("execution_time", 0) for r in results]
                pass_rate = sum(1 for r in results if r.get("status") == "passed") / len(results)
                
                time_variance = statistics.variance(execution_times) if len(execution_times) > 1 else 0
                
                repeatability_scores[category] = {
                    "sample_size": len(results),
                    "pass_rate": pass_rate,
                    "avg_execution_time": statistics.mean(execution_times),
                    "time_variance": time_variance,
                    "consistency_score": max(0, 1.0 - time_variance)
                }
        
        return {
            "category_analysis": repeatability_scores,
            "overall_repeatability": statistics.mean([
                score["consistency_score"] for score in repeatability_scores.values()
            ]) if repeatability_scores else 0
        }
    
    def _cross_agent_validation(self, test_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Perform cross-agent validation checks."""
        
        # Simulate cross-agent validation by checking result patterns
        cross_validation = {
            "agent_consistency": {},
            "result_correlation": 0.85,  # Simulated correlation
            "outlier_detection": []
        }
        
        # Find potential outliers in execution time
        execution_times = [r.get("execution_time", 0) for r in test_results]
        if execution_times:
            mean_time = statistics.mean(execution_times)
            std_time = statistics.stdev(execution_times) if len(execution_times) > 1 else 0
            
            for result in test_results:
                exec_time = result.get("execution_time", 0)
                if abs(exec_time - mean_time) > 2 * std_time:
                    cross_validation["outlier_detection"].append({
                        "test_id": result.get("test_id"),
                        "execution_time": exec_time,
                        "deviation": abs(exec_time - mean_time)
                    })
        
        return cross_validation
    
    def _analyze_performance(self, test_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze performance metrics from test execution."""
        
        execution_times = [r.get("execution_time", 0) for r in test_results]
        
        if not execution_times:
            return {"error": "No execution times available"}
        
        performance_metrics = {
            "total_execution_time": sum(execution_times),
            "average_execution_time": statistics.mean(execution_times),
            "median_execution_time": statistics.median(execution_times),
            "min_execution_time": min(execution_times),
            "max_execution_time": max(execution_times),
            "execution_time_std": statistics.stdev(execution_times) if len(execution_times) > 1 else 0
        }
        
        # Analyze performance trends
        fast_tests = [t for t in test_results if t.get("execution_time", 0) < performance_metrics["average_execution_time"]]
        slow_tests = [t for t in test_results if t.get("execution_time", 0) > performance_metrics["average_execution_time"]]
        
        performance_metrics.update({
            "fast_tests_count": len(fast_tests),
            "slow_tests_count": len(slow_tests),
            "performance_distribution": {
                "fast": len(fast_tests) / len(test_results),
                "slow": len(slow_tests) / len(test_results)
            }
        })
        
        return performance_metrics
    
    def _calculate_quality_metrics(self, test_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate overall quality metrics for the test run."""
        
        total_tests = len(test_results)
        if total_tests == 0:
            return {"error": "No test results to analyze"}
        
        passed_tests = sum(1 for r in test_results if r.get("status") == "passed")
        failed_tests = sum(1 for r in test_results if r.get("status") == "failed")
        
        artifacts_captured = sum(1 for r in test_results if r.get("artifacts"))
        
        quality_metrics = {
            "pass_rate": passed_tests / total_tests,
            "fail_rate": failed_tests / total_tests,
            "artifact_capture_rate": artifacts_captured / total_tests,
            "overall_quality_score": 0
        }
        
        # Calculate weighted quality score
        quality_score = (
            quality_metrics["pass_rate"] * 0.4 +
            quality_metrics["artifact_capture_rate"] * 0.3 +
            (1 - quality_metrics["fail_rate"]) * 0.3
        )
        
        quality_metrics["overall_quality_score"] = quality_score
        quality_metrics["quality_grade"] = self._get_quality_grade(quality_score)
        
        return quality_metrics
    
    def _get_quality_grade(self, score: float) -> str:
        """Convert quality score to letter grade."""
        if score >= 0.9:
            return "A"
        elif score >= 0.8:
            return "B"
        elif score >= 0.7:
            return "C"
        elif score >= 0.6:
            return "D"
        else:
            return "F"
    
    def _generate_recommendations(self, test_results: List[Dict[str, Any]], validation_results: Dict[str, Any]) -> List[str]:
        """Generate actionable recommendations based on analysis."""
        
        recommendations = []
        
        # Performance recommendations
        execution_times = [r.get("execution_time", 0) for r in test_results]
        if execution_times:
            avg_time = statistics.mean(execution_times)
            if avg_time > 5.0:
                recommendations.append("Consider optimizing test execution time - average time is high")
        
        # Quality recommendations
        pass_rate = sum(1 for r in test_results if r.get("status") == "passed") / len(test_results)
        if pass_rate < 0.8:
            recommendations.append("Investigate failed tests - pass rate is below 80%")
        
        # Validation recommendations
        if validation_results.get("validation_score", 1.0) < 0.9:
            recommendations.append("Address validation issues in test results")
        
        # Artifact recommendations
        artifact_rate = sum(1 for r in test_results if r.get("artifacts")) / len(test_results)
        if artifact_rate < 0.8:
            recommendations.append("Improve artifact capture - some tests missing evidence")
        
        return recommendations
    
    def _generate_triage_notes(self, test_results: List[Dict[str, Any]], validation_results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate triage notes for failed tests and issues."""
        
        triage_notes = []
        
        # Analyze failed tests
        failed_tests = [r for r in test_results if r.get("status") == "failed"]
        for failed_test in failed_tests:
            triage_notes.append({
                "type": "test_failure",
                "test_id": failed_test.get("test_id"),
                "priority": "high",
                "issue": failed_test.get("error_message", "Unknown failure"),
                "suggested_action": "Review test logic and target application state"
            })
        
        # Analyze validation issues
        for issue in validation_results.get("validation_issues", []):
            triage_notes.append({
                "type": "validation_issue",
                "test_id": issue.get("test_id"),
                "priority": "medium",
                "issues": issue.get("issues", []),
                "suggested_action": "Fix test result structure and data collection"
            })
        
        return triage_notes
