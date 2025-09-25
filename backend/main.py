import os
import time
import json
import asyncio
from typing import List, Dict, Any
from concurrent.futures import ThreadPoolExecutor
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

# Import agents
from agents.planner import PlannerAgent
from agents.ranker import RankerAgent
from agents.executor import ExecutorAgent

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Multi-Agent NimbleMind Testing API",
    description="AI-powered automatic testing system for NimbleMind game",
    version="2.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state management
test_cases = []
ranked_test_cases = []
execution_results = {"results": [], "timestamp": None}

# Configuration
MAX_CONCURRENT_TESTS = 2  # Maximum 2 browsers to prevent conflicts
DEFAULT_TEST_COUNT = 20
DEFAULT_EXECUTION_COUNT = 10

# Initialize agents
planner_agent = PlannerAgent()
ranker_agent = RankerAgent()

@app.on_event("startup")
async def startup_event():
    """Application startup event."""
    print(" Multi-Agent NimbleMind Testing API Starting...")
    print(" Target: https://play.ezygamers.com/")
    print(" AI Agents: Planner, Ranker, Executor")
    print(" Mode: FULLY AUTOMATIC - No confirmations needed")
    print(" Max Concurrent Tests: 2 browsers")
    
    # Check API configuration
    perplexity_key = os.getenv("PERPLEXITY_API_KEY", "")
    if perplexity_key:
        print(f" Perplexity API configured (length: {len(perplexity_key)})")
    else:
        print("  Perplexity API not configured - using local generation")

@app.get("/")
def read_root():
    """API root endpoint with system status."""
    perplexity_key = os.getenv("PERPLEXITY_API_KEY", "")
    
    return {
        "message": "Multi-Agent NimbleMind Testing API",
        "version": "2.0.0",
        "status": "active",
        "mode": "fully_automatic",
        "features": {
            "max_concurrent_tests": MAX_CONCURRENT_TESTS,
            "detection_method": "automatic_execution",
            "confirmations_required": False,
            "perplexity_api_configured": bool(perplexity_key),
            "target_game": "NimbleMind",
            "target_url": "https://play.ezygamers.com/"
        },
        "endpoints": {
            "plan": "POST /plan - Generate test cases",
            "rank": "POST /rank - Rank test cases", 
            "execute": "POST /execute - Execute tests automatically",
            "status": "GET /status - System status",
            "report": "GET /report - Test results"
        }
    }

@app.get("/status")
def get_status():
    """Get current system status."""
    return {
        "test_cases_generated": len(test_cases),
        "test_cases_ranked": len(ranked_test_cases),
        "last_execution": execution_results.get("timestamp"),
        "total_results": len(execution_results.get("results", [])),
        "max_concurrent_tests": MAX_CONCURRENT_TESTS,
        "detection_method": "automatic_execution",
        "mode": "fully_automatic",
        "confirmations_required": False,
        "api_ready": True,
        "agents_status": {
            "planner": "ready",
            "ranker": "ready", 
            "executor": "ready"
        }
    }

@app.post("/plan")
async def generate_test_cases(request_data: Dict[str, Any] = None):
    """Generate NimbleMind test cases using AI planner."""
    global test_cases
    
    try:
        # Extract parameters
        if request_data is None:
            request_data = {}
            
        target_url = request_data.get("target_url", "https://play.ezygamers.com/")
        num_cases = request_data.get("num_cases", DEFAULT_TEST_COUNT)
        
        print(f" Generating {num_cases} AI-powered test cases using Perplexity Sonar Pro...")
        
        # Generate test cases
        test_cases = planner_agent.generate_test_cases(target_url, num_cases)
        
        if not test_cases:
            raise HTTPException(status_code=500, detail="Failed to generate test cases")
        
        print(f"Generated {len(test_cases)} test cases successfully")
        
        return {
            "status": "success",
            "message": f"Generated {len(test_cases)} test cases",
            "test_cases": test_cases,
            "generation_method": "perplexity_ai" if planner_agent.perplexity_api_key else "local_enhanced"
        }
        
    except Exception as e:
        print(f" Test case generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Test case generation failed: {str(e)}")

@app.post("/rank")
async def rank_test_cases():
    """Rank test cases using AI ranker."""
    global ranked_test_cases
    
    try:
        if not test_cases:
            raise HTTPException(status_code=400, detail="No test cases available. Generate test cases first.")
        
        print(f" Ranking {len(test_cases)} test cases with NimbleMind-specific criteria...")
        
        # Rank test cases
        ranked_test_cases = ranker_agent.rank_test_cases(test_cases.copy())
        
        if not ranked_test_cases:
            raise HTTPException(status_code=500, detail="Failed to rank test cases")
        
        # Generate insights
        insights = ranker_agent.get_ranking_insights(ranked_test_cases)
        
        print(f" Ranked {len(ranked_test_cases)} test cases successfully")
        
        return {
            "status": "success",
            "message": f"Ranked {len(ranked_test_cases)} test cases",
            "ranked_test_cases": ranked_test_cases,
            "insights": insights
        }
        
    except Exception as e:
        print(f" Test case ranking failed: {e}")
        raise HTTPException(status_code=500, detail=f"Test case ranking failed: {str(e)}")

@app.post("/execute")
async def execute_tests(request_data: Dict[str, Any] = None):
    """Execute tests automatically with no confirmations needed."""
    global execution_results
    
    try:
        if not ranked_test_cases:
            raise HTTPException(status_code=400, detail="No ranked test cases available. Generate and rank test cases first.")
        
        # Extract parameters
        if request_data is None:
            request_data = {}
            
        num_tests = min(request_data.get("num_tests", DEFAULT_EXECUTION_COUNT), len(ranked_test_cases))
        
        # Select top test cases for execution
        selected_cases = ranked_test_cases[:num_tests]
        
        print(f" Orchestrating execution of {len(selected_cases)} test cases")
        print(f"Maximum {MAX_CONCURRENT_TESTS} concurrent browsers")
        print(" Mode: FULLY AUTOMATIC - No user input required")
        
        # Execute tests in controlled batches
        all_results = await execute_tests_in_batches(selected_cases)
        
        # Store results
        execution_results = {
            "results": all_results,
            "timestamp": time.time(),
            "total_executed": len(all_results),
            "max_concurrent": MAX_CONCURRENT_TESTS,
            "detection_method": "automatic_execution",
            "mode": "fully_automatic"
        }
        
        # Generate summary
        summary = generate_execution_summary(all_results)
        
        print(f" Automatic test execution completed: {summary['passed']}/{summary['total']} passed")
        
        return {
            "status": "success",
            "message": f"Executed {len(all_results)} test cases automatically",
            "results": all_results,
            "summary": summary,
            "execution_details": {
                "max_concurrent_browsers": MAX_CONCURRENT_TESTS,
                "detection_method": "automatic_execution",
                "mode": "fully_automatic",
                "confirmations_required": False
            }
        }
        
    except Exception as e:
        print(f" Test execution failed: {e}")
        raise HTTPException(status_code=500, detail=f"Test execution failed: {str(e)}")

async def execute_tests_in_batches(test_cases: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Execute tests in controlled batches automatically."""
    
    batch_size = MAX_CONCURRENT_TESTS  # Maximum 2 browsers
    all_results = []
    
    # Process in small batches
    for i in range(0, len(test_cases), batch_size):
        batch = test_cases[i:i + batch_size]
        
        print(f" Processing batch {i//batch_size + 1}: {len(batch)} tests")
        
        # Execute batch with limited thread pool
        batch_results = await execute_batch_with_timeout(batch, batch_size)
        all_results.extend(batch_results)
        
        print(f" Completed batch of {len(batch)} tests")
        
        # Wait between batches to ensure cleanup
        if i + batch_size < len(test_cases):
            print(" Waiting between batches for cleanup...")
            await asyncio.sleep(3)
    
    return all_results

async def execute_batch_with_timeout(batch: List[Dict[str, Any]], max_workers: int) -> List[Dict[str, Any]]:
    """Execute a batch of tests with timeout protection."""
    
    loop = asyncio.get_event_loop()
    
    try:
        # Use ThreadPoolExecutor with limited workers
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            futures = [
                loop.run_in_executor(executor, execute_single_test_safely, test_case)
                for test_case in batch
            ]
            
            # Wait for completion with timeout (5 minutes per batch)
            batch_results = await asyncio.wait_for(
                asyncio.gather(*futures, return_exceptions=True),
                timeout=300  # 5 minutes timeout per batch
            )
            
            # Process results and handle exceptions
            processed_results = []
            for i, result in enumerate(batch_results):
                if isinstance(result, Exception):
                    # Create error result for failed test
                    error_result = {
                        "test_id": batch[i].get("id", i),
                        "title": batch[i].get("title", "Unknown Test"),
                        "status": "failed",
                        "error_message": f"Execution exception: {str(result)}",
                        "start_time": time.time(),
                        "end_time": time.time(),
                        "execution_time": 0,
                        "steps_executed": [],
                        "artifacts": []
                    }
                    processed_results.append(error_result)
                else:
                    processed_results.append(result)
            
            return processed_results
            
    except asyncio.TimeoutError:
        print(" Batch execution timeout - some tests may not have completed")
        return []
    except Exception as e:
        print(f" Batch execution error: {e}")
        return []

def execute_single_test_safely(test_case: Dict[str, Any]) -> Dict[str, Any]:
    """Execute a single test case automatically with proper error handling and cleanup."""
    
    executor_agent = None
    
    try:
        # Create fresh executor for each test
        executor_agent = ExecutorAgent()
        
        # Execute test case automatically
        result = executor_agent.execute_test_case(test_case)
        
        return result
        
    except Exception as e:
        print(f" Single test execution failed: {e}")
        
        # Return error result
        return {
            "test_id": test_case.get("id", 0),
            "title": test_case.get("title", "Unknown Test"),
            "status": "failed",
            "error_message": f"Test execution failed: {str(e)}",
            "start_time": time.time(),
            "end_time": time.time(),
            "execution_time": 0,
            "steps_executed": [],
            "artifacts": []
        }
        
    finally:
        # Ensure cleanup
        if executor_agent:
            try:
                executor_agent.cleanup()
            except Exception as cleanup_error:
                print(f" Cleanup warning: {cleanup_error}")

def generate_execution_summary(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Generate summary statistics from execution results."""
    
    total = len(results)
    if total == 0:
        return {"total": 0, "passed": 0, "failed": 0, "pass_rate": 0.0}
    
    passed = sum(1 for r in results if r.get("status") == "passed")
    failed = total - passed
    pass_rate = passed / total
    
    avg_execution_time = sum(r.get("execution_time", 0) for r in results) / total
    
    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "pass_rate": pass_rate,
        "average_execution_time": avg_execution_time,
        "max_concurrent_browsers": MAX_CONCURRENT_TESTS,
        "detection_method": "automatic_execution",
        "mode": "fully_automatic"
    }

@app.get("/report")
def get_test_report():
    """Get comprehensive test execution report."""
    
    if not execution_results.get("results"):
        return {
            "status": "no_results",
            "message": "No test execution results available",
            "summary": {
                "total": 0,
                "passed": 0,
                "failed": 0,
                "pass_rate": 0.0
            }
        }
    
    results = execution_results["results"]
    summary = generate_execution_summary(results)
    
    # Generate detailed insights
    insights = {
        "top_failures": [
            {
                "test_id": r.get("test_id"),
                "title": r.get("title"),
                "error": r.get("error_message", "Unknown error")[:100]
            }
            for r in results if r.get("status") == "failed"
        ][:5],
        
        "top_successes": [
            {
                "test_id": r.get("test_id"),
                "title": r.get("title"),
                "execution_time": r.get("execution_time", 0)
            }
            for r in results if r.get("status") == "passed"
        ][:5],
        
        "performance_metrics": {
            "average_execution_time": summary.get("average_execution_time", 0),
            "fastest_test": min((r.get("execution_time", 999) for r in results if r.get("execution_time")), default=0),
            "slowest_test": max((r.get("execution_time", 0) for r in results if r.get("execution_time")), default=0),
            "total_execution_time": sum(r.get("execution_time", 0) for r in results)
        }
    }
    
    # Test categories analysis
    categories = {}
    for result in results:
        category = "general"
        for case in ranked_test_cases:
            if case.get("id") == result.get("test_id"):
                category = case.get("category", "general")
                break
        
        if category not in categories:
            categories[category] = {"total": 0, "passed": 0, "failed": 0}
        
        categories[category]["total"] += 1
        if result.get("status") == "passed":
            categories[category]["passed"] += 1
        else:
            categories[category]["failed"] += 1
    
    # Calculate pass rates for categories
    for cat_data in categories.values():
        if cat_data["total"] > 0:
            cat_data["pass_rate"] = cat_data["passed"] / cat_data["total"]
        else:
            cat_data["pass_rate"] = 0.0
    
    return {
        "status": "success",
        "execution_timestamp": execution_results.get("timestamp"),
        "summary": summary,
        "insights": insights,
        "category_analysis": categories,
        "configuration": {
            "max_concurrent_browsers": MAX_CONCURRENT_TESTS,
            "detection_method": "automatic_execution",
            "mode": "fully_automatic",
            "confirmations_required": False,
            "target_url": "https://play.ezygamers.com/"
        },
        "detailed_results": results
    }

@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "uptime_message": "Multi-Agent NimbleMind Testing API is running",
        "version": "2.0.0",
        "mode": "fully_automatic"
    }

@app.get("/test-cases")
def get_test_cases():
    """Get currently generated test cases."""
    return {
        "count": len(test_cases),
        "test_cases": test_cases
    }

@app.get("/ranked-test-cases")
def get_ranked_test_cases():
    """Get currently ranked test cases."""
    return {
        "count": len(ranked_test_cases),
        "ranked_test_cases": ranked_test_cases
    }

@app.delete("/reset")
def reset_system():
    """Reset system state (clear all test cases and results)."""
    global test_cases, ranked_test_cases, execution_results
    
    test_cases = []
    ranked_test_cases = []
    execution_results = {"results": [], "timestamp": None}
    
    return {
        "status": "success",
        "message": "System state reset successfully"
    }

# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": "error",
            "message": exc.detail,
            "timestamp": time.time()
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions."""
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": f"Internal server error: {str(exc)}",
            "timestamp": time.time()
        }
    )

if __name__ == "__main__":
    import uvicorn
    
    print(" Starting Multi-Agent NimbleMind Testing API...")
    print(" Maximum 2 concurrent browsers")
    print(" FULLY AUTOMATIC MODE - No confirmations needed")
    print(" Direct results generation")
    
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )
