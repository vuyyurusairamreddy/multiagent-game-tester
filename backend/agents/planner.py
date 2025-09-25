import os
import requests
import json
import random
from typing import List, Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class PlannerAgent:
    """
    Enhanced PlannerAgent with Perplexity API support and NimbleMind-specific tests.
    """
    
    def __init__(self):
        self.perplexity_api_key = os.getenv("PERPLEXITY_API_KEY", "").strip()
        self.perplexity_url = "https://api.perplexity.ai/chat/completions"
        self.model = "llama-3.1-sonar-large-128k-online"
        
        if self.perplexity_api_key:
            print(f" Perplexity API key loaded (length: {len(self.perplexity_api_key)})")
        else:
            print("No Perplexity API key found in environment")
        
    def generate_test_cases(self, target_url: str, num_cases: int = 20) -> List[Dict[str, Any]]:
        """Generate NimbleMind-specific test cases."""
        
        print(f" Generating {num_cases} AI-powered test cases using Perplexity Sonar Pro...")
        
        try:
            if self.perplexity_api_key:
                ai_tests = self._generate_ai_test_cases(target_url, num_cases)
                if ai_tests and len(ai_tests) >= num_cases // 2:
                    print(f" Generated {len(ai_tests)} AI-powered test cases")
                    return ai_tests[:num_cases]
            
            print(" No Perplexity API key provided, using local generation")
            return self._generate_enhanced_local_tests(num_cases)
                
        except Exception as e:
            print(f" AI generation failed: {e}")
            print(" Falling back to enhanced local test generation")
            return self._generate_enhanced_local_tests(num_cases)
    
    def _generate_ai_test_cases(self, target_url: str, num_cases: int) -> List[Dict[str, Any]]:
        """Generate test cases using Perplexity API."""
        
        prompt = f"""
Generate {num_cases} comprehensive test cases for NimbleMind game at {target_url}.

GAME RULES:
- Match identical adjacent numbers (e.g., 7=7, not 1+9=10)
- Only horizontal or vertical adjacency (no diagonal)
- Tutorial has 8 steps, then reaches Stage 1
- Multi-language support: English, Hindi, Kannada, Tamil, Telugu

TEST CASE FORMAT:
{{
  "id": number,
  "category": "category_name", 
  "title": "Test Name",
  "description": "Test description",
  "steps": ["Step 1", "Step 2", "Step 3"],
  "expected_result": "Expected outcome",
  "priority": "high/medium/low"
}}

CATEGORIES:
1. core_gameplay - Same number matching, adjacency rules
2. ui_interaction - Language, settings, tutorial navigation
3. game_rules - Horizontal/vertical matching only
4. performance - Load times, response times
5. edge_cases - Game over, no moves available
6. accessibility - Keyboard, touch interactions

Return exactly {num_cases} test cases as JSON array.
"""
        
        headers = {
            "Authorization": f"Bearer {self.perplexity_api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "You are an expert test automation engineer."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.3,
            "max_tokens": 4000
        }
        
        try:
            response = requests.post(self.perplexity_url, json=payload, headers=headers, timeout=30)
            
            if response.status_code == 200:
                ai_response = response.json()
                content = ai_response["choices"][0]["message"]["content"]
                return self._parse_ai_response(content)
            else:
                print(f" Perplexity API error: {response.status_code}")
                return []
                
        except Exception as e:
            print(f" Perplexity API request failed: {e}")
            return []
    
    def _parse_ai_response(self, content: str) -> List[Dict[str, Any]]:
        """Parse AI response into test cases."""
        try:
            start_idx = content.find('[')
            end_idx = content.rfind(']') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = content[start_idx:end_idx]
                test_cases = json.loads(json_str)
                
                validated_cases = []
                for i, case in enumerate(test_cases):
                    if self._validate_test_case(case):
                        case["id"] = i + 1
                        validated_cases.append(case)
                
                return validated_cases
            
            return []
        except Exception as e:
            print(f" Failed to parse AI response: {e}")
            return []
    
    def _validate_test_case(self, case: Dict[str, Any]) -> bool:
        """Validate test case structure."""
        required_fields = ["title", "description", "steps", "expected_result"]
        
        for field in required_fields:
            if field not in case or not case[field]:
                return False
        
        if not isinstance(case["steps"], list) or len(case["steps"]) == 0:
            return False
        
        # Set defaults
        if "category" not in case:
            case["category"] = "ai_generated"
        if "priority" not in case:
            case["priority"] = "medium"
        
        return True
    
    def _generate_enhanced_local_tests(self, num_cases: int) -> List[Dict[str, Any]]:
        """Generate enhanced local test cases for NimbleMind."""
        
        print(f" Generating {num_cases} enhanced local test cases...")
        
        core_tests = [
            {
                "id": 1,
                "category": "core_gameplay",
                "title": "NimbleMind Same Number Matching",
                "description": "Test matching identical adjacent numbers in NimbleMind",
                "steps": [
                    "Navigate to NimbleMind game",
                    "Start new game session", 
                    "Locate two horizontally adjacent identical numbers (e.g., 5 and 5)",
                    "Click first number tile",
                    "Click second identical adjacent number tile",
                    "Verify numbers combine and disappear",
                    "Verify score increases appropriately"
                ],
                "expected_result": "Adjacent identical numbers combine successfully with score increase",
                "priority": "high"
            },
            {
                "id": 2,
                "category": "core_gameplay",
                "title": "Invalid Different Number Combination",
                "description": "Ensure different numbers cannot be combined in NimbleMind",
                "steps": [
                    "Start NimbleMind game",
                    "Find two adjacent different numbers (e.g., 3 and 7)",
                    "Attempt to click both numbers in sequence",
                    "Verify no combination occurs",
                    "Verify numbers remain on game board",
                    "Verify score remains unchanged"
                ],
                "expected_result": "Different numbers cannot be combined",
                "priority": "high"
            },
            {
                "id": 3,
                "category": "game_rules",
                "title": "Vertical Adjacent Number Matching",
                "description": "Test vertical adjacency rule in NimbleMind",
                "steps": [
                    "Launch NimbleMind game",
                    "Identify vertically adjacent identical numbers",
                    "Click top number tile",
                    "Click bottom identical number tile",
                    "Verify successful vertical matching",
                    "Confirm score update"
                ],
                "expected_result": "Vertical adjacent same numbers match correctly",
                "priority": "high"
            },
            {
                "id": 4,
                "category": "game_rules",
                "title": "Diagonal Non-Matching Validation", 
                "description": "Confirm diagonal same numbers cannot match",
                "steps": [
                    "Start new NimbleMind session",
                    "Locate diagonally adjacent identical numbers",
                    "Attempt to click both diagonal numbers",
                    "Verify no matching occurs",
                    "Confirm diagonal restriction maintained"
                ],
                "expected_result": "Diagonal matching properly prevented",
                "priority": "medium"
            },
            {
                "id": 5,
                "category": "ui_interaction",
                "title": "Multi-Language Interface Testing",
                "description": "Validate NimbleMind's multi-language support",
                "steps": [
                    "Access NimbleMind language selection",
                    "Verify all 5 languages available: English, हिन्दी, ಕನ್ನಡ, தமிழ், తెలుగు",
                    "Select each language option",
                    "Verify UI elements translate correctly",
                    "Test game functionality in different languages"
                ],
                "expected_result": "All languages function correctly",
                "priority": "high"
            },
            {
                "id": 6,
                "category": "ui_interaction", 
                "title": "Game Controls and Navigation",
                "description": "Test NimbleMind's primary controls",
                "steps": [
                    "Access NimbleMind main interface",
                    "Test 'New Game' button functionality", 
                    "Verify 'Settings' menu accessibility",
                    "Check 'Tutorial' system operation",
                    "Test pause/resume functionality if available"
                ],
                "expected_result": "All primary controls work smoothly",
                "priority": "medium"
            },
            {
                "id": 7,
                "category": "performance",
                "title": "NimbleMind Load Time Performance",
                "description": "Measure and validate game loading performance",
                "steps": [
                    "Clear browser cache completely",
                    "Navigate to NimbleMind URL",
                    "Measure time from navigation to interactive game board",
                    "Verify all game elements load completely",
                    "Test interaction responsiveness immediately after load"
                ],
                "expected_result": "Game loads within acceptable time limits",
                "priority": "medium"
            },
            {
                "id": 8,
                "category": "performance",
                "title": "Rapid Interaction Response Time",
                "description": "Test system response to rapid consecutive matching",
                "steps": [
                    "Start NimbleMind game session",
                    "Perform rapid consecutive same-number matches",
                    "Monitor for lag or delayed responses", 
                    "Verify all matches register correctly",
                    "Check animation smoothness"
                ],
                "expected_result": "System handles rapid interactions smoothly",
                "priority": "low"
            },
            {
                "id": 9,
                "category": "edge_cases",
                "title": "Game Over Condition Handling",
                "description": "Test NimbleMind behavior when no valid moves remain",
                "steps": [
                    "Play NimbleMind until no same adjacent numbers remain",
                    "Verify game over condition is detected",
                    "Check for appropriate game over message",
                    "Test 'Try Again' or restart functionality",
                    "Verify game state resets properly"
                ],
                "expected_result": "Game over condition handled gracefully",
                "priority": "high"
            },
            {
                "id": 10,
                "category": "edge_cases",
                "title": "Single Number Remaining Scenario",
                "description": "Test behavior when only one number remains",
                "steps": [
                    "Play NimbleMind to single number remaining state",
                    "Verify no valid moves are possible",
                    "Check game completion or continuation logic",
                    "Test final score calculation and display"
                ],
                "expected_result": "Single number scenario handled appropriately",
                "priority": "medium"
            },
            {
                "id": 11,
                "category": "accessibility",
                "title": "Keyboard Navigation Support",
                "description": "Validate keyboard-only navigation and gameplay",
                "steps": [
                    "Navigate to NimbleMind using keyboard only",
                    "Use Tab key to move between number tiles",
                    "Use Enter/Space to select numbers", 
                    "Test same-number matching via keyboard",
                    "Verify all functions accessible via keyboard"
                ],
                "expected_result": "Complete keyboard accessibility",
                "priority": "medium"
            },
            {
                "id": 12,
                "category": "accessibility",
                "title": "Mobile Touch Interface Testing",
                "description": "Test touch-based gameplay on mobile devices",
                "steps": [
                    "Access NimbleMind on mobile browser",
                    "Test touch selection of number tiles",
                    "Verify touch targets are appropriately sized",
                    "Test same-number matching using touch input",
                    "Check for responsive design adaptation"
                ],
                "expected_result": "Touch interface provides smooth gameplay experience",
                "priority": "high"
            }
        ]
        
        # Generate additional variants if needed
        additional_tests = []
        if num_cases > len(core_tests):
            base_count = len(core_tests)
            for i in range(num_cases - base_count):
                base_test = random.choice(core_tests)
                variant_id = base_count + i + 1
                
                additional_tests.append({
                    "id": variant_id,
                    "category": base_test["category"],
                    "title": f"Advanced {base_test['title']} Variant",
                    "description": f"Extended testing scenario for {base_test['title']}",
                    "steps": base_test["steps"] + [
                        "Test with multiple number combinations",
                        "Verify consistent behavior across scenarios", 
                        "Check for edge case handling"
                    ],
                    "expected_result": f"Advanced validation of {base_test['expected_result']}",
                    "priority": random.choice(["high", "medium", "low"])
                })
        
        all_tests = core_tests + additional_tests
        print(f" Generated {len(all_tests[:num_cases])} local test cases")
        return all_tests[:num_cases]
