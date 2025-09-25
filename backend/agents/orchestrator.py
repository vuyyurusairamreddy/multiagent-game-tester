import time
import concurrent.futures
from typing import List, Dict, Any

class OrchestratorAgent:
    """
    OrchestratorAgent coordinates multiple executor agents.
    Manages parallel execution, load balancing, and result aggregation.
    """
    
    def __init__(self, max_parallel_agents: int = 3):
        self.max_parallel_agents = max_parallel_agents
        self.execution_stats = {
            "total_tests": 0,
            "passed": 0,
            "failed": 0,
            "start_time": None,
            "end_time": None
        }
    
    def coordinate_execution(self, test_cases: List[Dict[str, Any]], executor_agent) -> List[Dict[str, Any]]:
        """Coordinate execution of test cases across multiple agents."""
        
        self.execution_stats["total_tests"] = len(test_cases)
        self.execution_stats["start_time"] = time.time()
        
        print(f"Orchestrating execution of {len(test_cases)} test cases")
        
        # Split tests into batches for parallel execution
        batches = self._create_batches(test_cases)
        all_results = []
        
        # Execute batches in parallel
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_parallel_agents) as executor:
            future_to_batch = {
                executor.submit(self._execute_batch, batch, executor_agent): batch 
                for batch in batches
            }
            
            for future in concurrent.futures.as_completed(future_to_batch):
                batch = future_to_batch[future]
                try:
                    batch_results = future.result()
                    all_results.extend(batch_results)
                    print(f"Completed batch of {len(batch)} tests")
                except Exception as e:
                    print(f"Batch execution failed: {str(e)}")
                    # Create error results for failed batch
                    for test in batch:
                        all_results.append({
                            "test_id": test.get("id"),
                            "status": "failed",
                            "error_message": f"Batch execution failed: {str(e)}",
                            "execution_time": 0
                        })
        
        # Update execution stats
        self.execution_stats["end_time"] = time.time()
        for result in all_results:
            if result["status"] == "passed":
                self.execution_stats["passed"] += 1
            else:
                self.execution_stats["failed"] += 1
        
        # Add orchestration metadata to results
        orchestration_summary = {
            "orchestration_id": f"exec_{int(time.time())}",
            "execution_stats": self.execution_stats,
            "total_execution_time": self.execution_stats["end_time"] - self.execution_stats["start_time"],
            "parallel_agents_used": len(batches),
            "average_test_time": sum(r.get("execution_time", 0) for r in all_results) / len(all_results) if all_results else 0
        }
        
        return {
            "test_results": all_results,
            "orchestration_summary": orchestration_summary
        }
    
    def _create_batches(self, test_cases: List[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
        """Split test cases into batches for parallel execution."""
        
        batch_size = max(1, len(test_cases) // self.max_parallel_agents)
        batches = []
        
        for i in range(0, len(test_cases), batch_size):
            batch = test_cases[i:i + batch_size]
            batches.append(batch)
        
        return batches
    
    def _execute_batch(self, test_batch: List[Dict[str, Any]], executor_agent) -> List[Dict[str, Any]]:
        """Execute a batch of test cases using a single executor agent."""
        
        # Create a new executor instance for this batch
        batch_executor = executor_agent.__class__()
        batch_results = []
        
        try:
            for test_case in test_batch:
                result = batch_executor.execute_test_case(test_case)
                batch_results.append(result)
                
                # Add small delay between tests
                time.sleep(0.5)
                
        finally:
            # Cleanup executor resources
            batch_executor.cleanup()
        
        return batch_results
    
    def get_execution_summary(self) -> Dict[str, Any]:
        """Get summary of the orchestrated execution."""
        
        return {
            "execution_stats": self.execution_stats,
            "success_rate": (
                self.execution_stats["passed"] / self.execution_stats["total_tests"] 
                if self.execution_stats["total_tests"] > 0 else 0
            ),
            "total_time": (
                self.execution_stats["end_time"] - self.execution_stats["start_time"]
                if self.execution_stats["end_time"] and self.execution_stats["start_time"] else 0
            )
        }
