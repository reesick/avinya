import random 
from typing import List, Dict, Any
from collections import defaultdict
from app.models.video import Video
from app.models.user import User
from app.models.recommendation import Recommendation
from app.algorithms.base import BaseRecommendationAlgorithm

class KnowledgeBasedAlgorithm(BaseRecommendationAlgorithm):
    """Knowledge-based filtering focusing on learning progression"""
    
    def __init__(self, weight: float = 0.2):
        super().__init__("knowledge_based", weight)
        self.knowledge_graph = self._build_knowledge_graph()
    
    def recommend(
        self,
        user_profile: User,
        videos: List[Video],
        history: List[Dict[str, Any]],
        limit: int = 10
    ) -> List[Recommendation]:
        
        candidate_videos = self.filter_watched_videos(videos, history)
        
        if not candidate_videos:
            return []
        
        # Analyze user's knowledge state
        knowledge_state = self._analyze_knowledge_state(user_profile, history)
        
        # Identify knowledge gaps
        knowledge_gaps = self._identify_knowledge_gaps(knowledge_state)
        
        # Score videos based on learning value
        scored_videos = []
        for video in candidate_videos:
            # Calculate learning value
            gap_coverage = self._calculate_gap_coverage(video, knowledge_gaps)
            prerequisite_satisfaction = self._check_prerequisites(video, knowledge_state)
            progression_value = self._calculate_progression_value(video, user_profile)
            coherence_score = self._calculate_coherence_score(video, history)
            
            # Weighted final score
            final_score = (
                gap_coverage * 0.4 +
                prerequisite_satisfaction * 0.3 +
                progression_value * 0.2 +
                coherence_score * 0.1
            )
            
            if final_score > 0.2:  # Only include meaningful recommendations
                reason = self._generate_learning_reason(video, knowledge_gaps, gap_coverage)
                explanation = self._generate_learning_explanation(video, knowledge_gaps)
                
                scored_videos.append((
                    video,
                    final_score,
                    reason,
                    explanation
                ))
        
        # Sort by learning value
        scored_videos.sort(key=lambda x: x[1], reverse=True)
        
        # Create structured learning path
        recommendations = []
        for video, score, reason, explanation in scored_videos[:limit]:
            recommendations.append(
                Recommendation(
                    video=video,
                    score=score,
                    reason=reason,
                    strategy=self.name,
                    explanation=explanation
                )
            )
        
        return self.normalize_scores(recommendations)
    
    def _build_knowledge_graph(self) -> Dict[str, List[str]]:
        """Build a simple knowledge graph (dummy implementation)"""
        # In production, this would be a real knowledge graph
        # For now, create a simple prerequisite structure
        
        return {
            "python-basics": ["variables", "data-types", "operators"],
            "functions": ["python-basics"],
            "classes": ["functions", "python-basics"],
            "oop": ["classes", "inheritance", "polymorphism"],
            "data-structures": ["python-basics", "functions"],
            "algorithms": ["data-structures", "functions"],
            "web-basics": ["html", "css", "javascript"],
            "frontend": ["web-basics", "javascript"],
            "backend": ["python-basics", "databases"],
            "databases": ["python-basics"],
            "machine-learning": ["python-basics", "statistics", "linear-algebra"],
            "deep-learning": ["machine-learning", "neural-networks"],
            "cloud-computing": ["networking", "linux-basics"]
        }
    
    def _analyze_knowledge_state(self, user: User, history: List[Dict[str, Any]]) -> Dict[str, float]:
        """Analyze what concepts the user knows"""
        knowledge_state = {}
        
        # Start with user's skill level
        base_knowledge = min(user.skill_level / 100, 1.0)
        
        # Add concepts from interests (user is interested in these)
        for interest in user.interests:
            knowledge_state[interest] = base_knowledge * 0.7
        
        # Update based on watch history
        for record in history:
            video_id = record.get("video_id")
            completion = record.get("completion_rate", 0)
            quiz_score = record.get("quiz_score", 0) / 100 if record.get("quiz_score") else 0
            
            # In production, we'd look up video concepts
            # For dummy data, simulate concept learning
            learning_score = (completion * 0.6 + quiz_score * 0.4)
            
            # Add some random concepts
            concepts = ["python-basics", "functions", "data-types", "algorithms"]
            for concept in random.sample(concepts, random.randint(1, 2)):
                knowledge_state[concept] = max(knowledge_state.get(concept, 0), learning_score)
        
        return knowledge_state
    
    def _identify_knowledge_gaps(self, knowledge_state: Dict[str, float]) -> List[str]:
        """Identify concepts user needs to learn"""
        gaps = []
        
        # Concepts with low knowledge (< 0.5)
        for concept, score in knowledge_state.items():
            if score < 0.5:
                gaps.append(concept)
        
        # If no specific gaps, suggest next-level concepts
        if not gaps:
            # Based on knowledge graph, find next concepts
            all_concepts = list(self.knowledge_graph.keys())
            known_concepts = [c for c, s in knowledge_state.items() if s > 0.7]
            
            for known in known_concepts:
                if known in self.knowledge_graph:
                    for next_concept in self.knowledge_graph[known]:
                        if next_concept not in known_concepts:
                            gaps.append(next_concept)
        
        # Limit gaps to top 5
        return gaps[:5]
    
    def _calculate_gap_coverage(self, video: Video, knowledge_gaps: List[str]) -> float:
        """Calculate how many knowledge gaps this video covers"""
        if not knowledge_gaps:
            return 0.0
        
        # Check video concepts against gaps
        video_concepts = [c.lower() for c in video.concepts]
        gaps_lower = [g.lower() for g in knowledge_gaps]
        
        # Direct matches
        direct_matches = set(video_concepts) & set(gaps_lower)
        
        # Partial matches
        partial_matches = 0
        for concept in video_concepts:
            for gap in gaps_lower:
                if gap in concept or concept in gap:
                    partial_matches += 0.5
        
        total_matches = len(direct_matches) + partial_matches
        return min(total_matches / len(knowledge_gaps), 1.0)
    
    def _check_prerequisites(self, video: Video, knowledge_state: Dict[str, float]) -> float:
        """Check if user has necessary prerequisites"""
        if not video.prerequisites:
            return 1.0
        
        satisfaction = 0
        for prereq in video.prerequisites:
            prereq_lower = prereq.lower()
            
            # Check if user knows this prerequisite
            if prereq_lower in knowledge_state:
                satisfaction += knowledge_state[prereq_lower]
            else:
                # Check for related concepts
                for known_concept, score in knowledge_state.items():
                    if prereq_lower in known_concept.lower() or known_concept.lower() in prereq_lower:
                        satisfaction += score * 0.5
                        break
                else:
                    satisfaction += 0.2  # Some assumed knowledge
        
        return satisfaction / len(video.prerequisites)
    
    def _calculate_progression_value(self, video: Video, user: User) -> float:
        """Calculate if this is the right next step"""
        difficulty_map = {"beginner": 30, "intermediate": 60, "advanced": 85}
        video_level = difficulty_map.get(video.difficulty.value, 50)
        
        # Ideal progression: slightly above current level (10-25 points)
        ideal_min = user.skill_level + 10
        ideal_max = user.skill_level + 25
        
        if ideal_min <= video_level <= ideal_max:
            return 1.0
        elif user.skill_level - 5 <= video_level < ideal_min:
            return 0.6  # Reinforcement
        elif video_level > ideal_max:
            return 0.3  # Too advanced
        else:
            return 0.1  # Too basic
    
    def _calculate_coherence_score(self, video: Video, history: List[Dict[str, Any]]) -> float:
        """Calculate how well this fits with recent learning"""
        if not history:
            return 0.5
        
        # Get recently watched video concepts (simulated)
        recent_concepts = []
        for record in history[-3:]:  # Last 3 watched
            # Simulate concepts from watched videos
            recent_concepts.extend(["python", "programming", "coding"])
        
        # Check overlap with current video
        video_concepts = [c.lower() for c in video.concepts]
        overlap = len(set(recent_concepts) & set(video_concepts))
        
        # Some overlap is good (coherence), too much is repetitive
        if overlap == 0:
            return 0.3  # No coherence
        elif overlap == 1:
            return 0.7  # Good coherence
        elif overlap >= 2:
            return 0.4  # Possibly repetitive
        else:
            return 0.5
    
    def _generate_learning_reason(self, video: Video, knowledge_gaps: List[str], gap_coverage: float) -> str:
        """Generate reason focused on learning value"""
        if gap_coverage > 0.7:
            return "Directly addresses your knowledge gaps"
        elif gap_coverage > 0.4:
            return "Helps build foundational knowledge"
        elif video.difficulty.value == "beginner":
            return "Builds essential foundations"
        elif video.difficulty.value == "intermediate":
            return "Takes your skills to the next level"
        else:
            return "Challenges you with advanced concepts"
    
    def _generate_learning_explanation(self, video: Video, knowledge_gaps: List[str]) -> str:
        """Generate detailed learning explanation"""
        if knowledge_gaps:
            covered_gaps = [gap for gap in knowledge_gaps if any(
                gap.lower() in concept.lower() for concept in video.concepts
            )][:2]
            
            if covered_gaps:
                return f"Covers {len(covered_gaps)} key concepts you need: {', '.join(covered_gaps)}"
        
        return f"Structured {video.difficulty.value}-level content for progressive learning"