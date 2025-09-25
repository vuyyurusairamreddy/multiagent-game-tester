import random
from typing import List, Dict, Any

class RankerAgent:
    """
    Enhanced RankerAgent with NimbleMind-specific ranking criteria.
    """
    
    def __init__(self):
        self.nimble_priority_weights = {
            "core_gameplay": 1.0,      # Highest priority
            "game_rules": 0.9,         # Game mechanics
            "ui_interaction": 0.8,     # User interface
            "edge_cases": 0.7,         # Edge scenarios
            "accessibility": 0.6,      # Accessibility features
            "performance": 0.5         # Performance testing
        }
    
    def rank_test_cases(self, test_cases: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Rank test cases with NimbleMind-specific criteria."""
        
        print(f" Ranking {len(test_cases)} test cases with NimbleMind-specific criteria...")
        
        # Add ranking metrics to each test case
        for test_case in test_cases:
            ranking_score, ranking_details = self._calculate_nimble_ranking_score(test_case)
            test_case["ranking_score"] = ranking_score
            test_case["ranking_details"] = ranking_details
        
        # Sort by ranking score (highest first)
        ranked_cases = sorted(test_cases, key=lambda x: x.get("ranking_score", 0), reverse=True)
        
        # Add rank position
        for i, test_case in enumerate(ranked_cases):
            test_case["rank"] = i + 1
        
        print(f" Test cases ranked successfully. Top priority: {ranked_cases[0].get('title', 'Unknown')}")
        
        return ranked_cases
    
    def _calculate_nimble_ranking_score(self, test_case: Dict[str, Any]) -> tuple:
        """Calculate ranking score specific to NimbleMind testing."""
        
        # Base scores
        priority_score = self._get_priority_score(test_case.get("priority", "medium"))
        coverage_score = self._get_coverage_score(test_case)
        complexity_score = self._get_complexity_score(test_case)
        risk_score = self._get_risk_score(test_case)
        
        # NimbleMind-specific category weight
        category = test_case.get("category", "unknown")
        category_weight = self.nimble_priority_weights.get(category, 0.3)
        
        # Calculate weighted score
        total_score = (
            priority_score * 0.3 +
            coverage_score * 0.25 +
            complexity_score * 0.25 +
            risk_score * 0.2
        ) * category_weight
        
        ranking_details = {
            "priority_score": priority_score,
            "coverage_score": coverage_score,
            "complexity_score": complexity_score,
            "risk_score": risk_score,
            "category_weight": category_weight
        }
        
        return total_score, ranking_details
    
    def _get_priority_score(self, priority: str) -> float:
        """Get priority score."""
        priority_map = {
            "high": 1.0,
            "medium": 0.6,
            "low": 0.3
        }
        return priority_map.get(priority.lower(), 0.5)
    
    def _get_coverage_score(self, test_case: Dict[str, Any]) -> float:
        """Calculate coverage score based on test comprehensiveness."""
        
        steps = test_case.get("steps", [])
        description = test_case.get("description", "").lower()
        title = test_case.get("title", "").lower()
        
        score = 0.0
        
        # Step count score
        if len(steps) >= 6:
            score += 0.3
        elif len(steps) >= 4:
            score += 0.2
        elif len(steps) >= 2:
            score += 0.1
        
        # NimbleMind-specific keywords
        nimble_keywords = [
            "same number", "adjacent", "match", "score", "stage",
            "tutorial", "language", "touch", "keyboard", "game over"
        ]
        
        keyword_matches = sum(1 for keyword in nimble_keywords 
                            if keyword in description or keyword in title)
        score += min(keyword_matches * 0.1, 0.4)
        
        # Verification steps
        verification_keywords = ["verify", "check", "confirm", "validate"]
        verification_steps = sum(1 for step in steps 
                               if any(keyword in step.lower() for keyword in verification_keywords))
        score += min(verification_steps * 0.05, 0.3)
        
        return min(score, 1.0)
    
    def _get_complexity_score(self, test_case: Dict[str, Any]) -> float:
        """Calculate complexity score."""
        
        steps = test_case.get("steps", [])
        category = test_case.get("category", "")
        
        score = 0.0
        
        # Base complexity from step count
        step_count = len(steps)
        if step_count >= 7:
            score += 1.0
        elif step_count >= 5:
            score += 0.8
        elif step_count >= 3:
            score += 0.6
        else:
            score += 0.3
        
        # Category complexity
        complex_categories = ["core_gameplay", "game_rules", "edge_cases"]
        if category in complex_categories:
            score += 0.2
        
        # Interaction complexity
        interaction_keywords = ["click", "select", "navigate", "verify", "test"]
        interaction_count = sum(1 for step in steps 
                              if any(keyword in step.lower() for keyword in interaction_keywords))
        score += min(interaction_count * 0.05, 0.3)
        
        return min(score, 1.0)
    
    def _get_risk_score(self, test_case: Dict[str, Any]) -> float:
        """Calculate risk score (higher score = higher risk areas)."""
        
        title = test_case.get("title", "").lower()
        description = test_case.get("description", "").lower()
        category = test_case.get("category", "")
        
        score = 0.5  # Base risk score
        
        # High-risk areas in NimbleMind
        high_risk_keywords = [
            "game over", "edge case", "performance", "load time",
            "invalid", "error", "fail", "timeout"
        ]
        
        risk_matches = sum(1 for keyword in high_risk_keywords 
                          if keyword in title or keyword in description)
        score += min(risk_matches * 0.2, 0.4)
        
        # Category risk
        high_risk_categories = ["edge_cases", "performance"]
        if category in high_risk_categories:
            score += 0.1
        
        return min(score, 1.0)
    
    def get_ranking_insights(self, ranked_cases: List[Dict]) -> Dict[str, Any]:
        """Generate ranking insights."""
        
        if not ranked_cases:
            return {}
        
        categories = {}
        priorities = {"high": 0, "medium": 0, "low": 0}
        avg_score = sum(case.get("ranking_score", 0) for case in ranked_cases) / len(ranked_cases)
        
        for case in ranked_cases:
            cat = case.get("category", "unknown")
            categories[cat] = categories.get(cat, 0) + 1
            
            priority = case.get("priority", "medium")
            priorities[priority] += 1
        
        return {
            "total_cases": len(ranked_cases),
            "average_score": avg_score,
            "categories": categories,
            "priorities": priorities,
            "top_test": ranked_cases[0].get("title", "Unknown"),
            "top_score": ranked_cases[0].get("ranking_score", 0),
            "insights": [
                f"Ranked {len(ranked_cases)} NimbleMind-specific test cases",
                f"Average ranking score: {avg_score:.3f}",
                f"Top priority test: {ranked_cases[0].get('title', 'Unknown')}",
                f"Category distribution: {len(categories)} categories covered"
            ]
        }
