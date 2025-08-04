import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from django.db.models import Q, Count, Avg
from courses.models import Course, Enrollment
from users.models import Skill, UserSkill

class RecommendationEngine:
    """Engine for generating personalized course recommendations and learning paths"""
    
    def __init__(self):
        """Initialize the recommendation engine"""
        pass
    
    def generate_recommendations(self, user, user_skills=None, exclude_course_ids=None, limit=10):
        """Generate course recommendations for a user
        
        Args:
            user: The user to generate recommendations for
            user_skills: QuerySet of UserSkill objects (optional)
            exclude_course_ids: List of course IDs to exclude (optional)
            limit: Maximum number of recommendations to return
            
        Returns:
            List of dictionaries with course_id, relevance_score, and reason
        """
        if user_skills is None:
            user_skills = UserSkill.objects.filter(user=user)
        
        if exclude_course_ids is None:
            exclude_course_ids = []
        
        # Get the user's skill IDs and proficiency levels
        user_skill_dict = {}
        for us in user_skills:
            proficiency_value = self._get_proficiency_value(us.proficiency)
            user_skill_dict[us.skill_id] = proficiency_value
        
        # Get the user's preferences
        try:
            preferences = user.preferences
            preferred_difficulty = preferences.preferred_difficulty
            learning_style = preferences.learning_style
        except:
            preferred_difficulty = 'medium'
            learning_style = None
        
        # Get the user's career goals
        career_goals = user.career_goals.all()
        career_goal_titles = [goal.title for goal in career_goals]
        
        # Get courses that match the user's skill level and aren't already enrolled
        courses = Course.objects.exclude(id__in=exclude_course_ids)
        
        # Calculate relevance scores for each course
        recommendations = []
        for course in courses:
            # Skip courses that are too basic for the user's skill level
            course_skills = course.skills_taught.all()
            if all(skill.id in user_skill_dict and user_skill_dict[skill.id] >= 3 for skill in course_skills):
                continue
            
            # Calculate skill relevance
            skill_relevance = 0
            skill_match_count = 0
            for skill in course_skills:
                if skill.id in user_skill_dict:
                    # The user has this skill, but maybe not at expert level
                    proficiency = user_skill_dict[skill.id]
                    if proficiency < 3:  # Not yet an expert
                        skill_relevance += (3 - proficiency) / 3
                        skill_match_count += 1
                else:
                    # The user doesn't have this skill yet
                    skill_relevance += 1
                    skill_match_count += 1
            
            if skill_match_count > 0:
                skill_relevance /= skill_match_count
            
            # Calculate difficulty match
            difficulty_match = self._calculate_difficulty_match(course.difficulty, preferred_difficulty)
            
            # Calculate career relevance
            career_relevance = 0
            if career_goals.exists():
                # Check if course skills are relevant to career goals
                for skill in course_skills:
                    for goal in career_goals:
                        if goal.title.lower() in skill.name.lower() or skill.name.lower() in goal.title.lower():
                            career_relevance += 0.5
                        if goal.title.lower() in course.title.lower() or goal.title.lower() in course.description.lower():
                            career_relevance += 0.5
                
                career_relevance = min(career_relevance, 1.0)
            
            # Calculate overall relevance score
            relevance_score = (
                0.5 * skill_relevance +
                0.3 * difficulty_match +
                0.2 * career_relevance
            )
            
            # Generate reason for recommendation
            reason = self._generate_recommendation_reason(
                course, user_skill_dict, career_goal_titles, skill_relevance, difficulty_match
            )
            
            recommendations.append({
                'course_id': course.id,
                'relevance_score': relevance_score,
                'reason': reason
            })
        
        # Sort recommendations by relevance score and limit the results
        recommendations.sort(key=lambda x: x['relevance_score'], reverse=True)
        return recommendations[:limit]
    
    def generate_learning_path(self, user, target_career, user_skills=None):
        """Generate a learning path for a user based on their target career
        
        Args:
            user: The user to generate the learning path for
            target_career: The target career title
            user_skills: QuerySet of UserSkill objects (optional)
            
        Returns:
            List of dictionaries representing path items
        """
        if user_skills is None:
            user_skills = UserSkill.objects.filter(user=user)
        
        # Get the user's skill IDs and proficiency levels
        user_skill_dict = {}
        for us in user_skills:
            proficiency_value = self._get_proficiency_value(us.proficiency)
            user_skill_dict[us.skill_id] = proficiency_value
        
        # Find skills related to the target career
        career_related_skills = Skill.objects.filter(
            Q(name__icontains=target_career) | 
            Q(description__icontains=target_career) |
            Q(category__icontains=target_career)
        )
        
        # Find courses related to the target career or that teach career-related skills
        career_related_courses = Course.objects.filter(
            Q(title__icontains=target_career) | 
            Q(description__icontains=target_career) |
            Q(skills_taught__in=career_related_skills)
        ).distinct()
        
        # Get courses the user is already enrolled in
        enrolled_courses = Enrollment.objects.filter(user=user).values_list('course_id', flat=True)
        
        # Create a learning path with a mix of courses and skill milestones
        path_items = []
        
        # Add foundation courses first
        foundation_courses = career_related_courses.filter(difficulty='beginner')
        for course in foundation_courses:
            if course.id not in enrolled_courses:
                path_items.append({
                    'title': course.title,
                    'description': course.description,
                    'type': 'course',
                    'course_id': course.id,
                    'priority': 1,
                    'estimated_time': course.duration
                })
        
        # Add intermediate courses
        intermediate_courses = career_related_courses.filter(difficulty='intermediate')
        for course in intermediate_courses:
            if course.id not in enrolled_courses:
                path_items.append({
                    'title': course.title,
                    'description': course.description,
                    'type': 'course',
                    'course_id': course.id,
                    'priority': 2,
                    'estimated_time': course.duration
                })
        
        # Add advanced courses
        advanced_courses = career_related_courses.filter(difficulty__in=['advanced', 'expert'])
        for course in advanced_courses:
            if course.id not in enrolled_courses:
                path_items.append({
                    'title': course.title,
                    'description': course.description,
                    'type': 'course',
                    'course_id': course.id,
                    'priority': 3,
                    'estimated_time': course.duration
                })
        
        # Add skill milestones for career-related skills the user doesn't have
        for skill in career_related_skills:
            if skill.id not in user_skill_dict:
                # Check if this skill is already covered by a course in the path
                skill_covered = False
                for item in path_items:
                    if item['type'] == 'course':
                        course = Course.objects.get(id=item['course_id'])
                        if skill in course.skills_taught.all():
                            skill_covered = True
                            break
                
                if not skill_covered:
                    path_items.append({
                        'title': f"Acquire {skill.name} skill",
                        'description': f"Develop proficiency in {skill.name}",
                        'type': 'skill',
                        'skill_id': skill.id,
                        'priority': 2
                    })
        
        # Add a career milestone at the end
        path_items.append({
            'title': f"Achieve {target_career} career goal",
            'description': f"Successfully transition into a {target_career} role",
            'type': 'milestone',
            'priority': 1
        })
        
        return path_items
    
    def _get_proficiency_value(self, proficiency):
        """Convert proficiency string to numeric value"""
        proficiency_map = {
            'beginner': 1,
            'intermediate': 2,
            'advanced': 3,
            'expert': 4
        }
        return proficiency_map.get(proficiency, 1)
    
    def _calculate_difficulty_match(self, course_difficulty, preferred_difficulty):
        """Calculate how well a course difficulty matches user's preferred difficulty"""
        difficulty_values = {
            'beginner': 1,
            'intermediate': 2,
            'advanced': 3,
            'expert': 4,
            'easy': 1,
            'medium': 2,
            'hard': 3,
            'challenging': 4
        }
        
        course_value = difficulty_values.get(course_difficulty, 2)
        preferred_value = difficulty_values.get(preferred_difficulty, 2)
        
        # Perfect match
        if course_value == preferred_value:
            return 1.0
        # One level difference
        elif abs(course_value - preferred_value) == 1:
            return 0.7
        # Two levels difference
        elif abs(course_value - preferred_value) == 2:
            return 0.3
        # More than two levels difference
        else:
            return 0.0
    
    def _generate_recommendation_reason(self, course, user_skill_dict, career_goal_titles, 
                                        skill_relevance, difficulty_match):
        """Generate a human-readable reason for a course recommendation"""
        reasons = []
        
        # Skill-based reasons
        new_skills = []
        improved_skills = []
        
        for skill in course.skills_taught.all():
            if skill.id not in user_skill_dict:
                new_skills.append(skill.name)
            elif user_skill_dict[skill.id] < 3:  # Not yet an expert
                improved_skills.append(skill.name)
        
        if new_skills:
            if len(new_skills) == 1:
                reasons.append(f"Learn the new skill: {new_skills[0]}")
            else:
                skills_str = ", ".join(new_skills[:-1]) + " and " + new_skills[-1] if len(new_skills) > 1 else new_skills[0]
                reasons.append(f"Learn new skills: {skills_str}")
        
        if improved_skills:
            if len(improved_skills) == 1:
                reasons.append(f"Improve your proficiency in {improved_skills[0]}")
            else:
                skills_str = ", ".join(improved_skills[:-1]) + " and " + improved_skills[-1] if len(improved_skills) > 1 else improved_skills[0]
                reasons.append(f"Improve your proficiency in {skills_str}")
        
        # Difficulty-based reasons
        if difficulty_match > 0.8:
            reasons.append(f"The {course.difficulty} difficulty level is perfect for you")
        elif difficulty_match > 0.5:
            reasons.append(f"The {course.difficulty} difficulty level is suitable for you")
        
        # Career-based reasons
        for goal in career_goal_titles:
            if goal.lower() in course.title.lower() or goal.lower() in course.description.lower():
                reasons.append(f"Relevant to your {goal} career goal")
                break
        
        # If no specific reasons, add a generic one
        if not reasons:
            reasons.append("This course complements your learning profile")
        
        return ". ".join(reasons) + "."