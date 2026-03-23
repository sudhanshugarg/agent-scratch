"""
Mock internal database with employee and contact information.
This simulates an internal company/organization database.
"""

EMPLOYEES_DB = [
    {
        "id": "E001",
        "name": "Alice Johnson",
        "title": "Senior Software Engineer",
        "department": "Engineering",
        "email": "alice.johnson@company.com",
        "phone": "+1-555-0101",
        "location": "San Francisco, CA",
        "years_at_company": 5,
        "reports_to": "Bob Smith",
        "skills": ["Python", "JavaScript", "AWS", "Kubernetes"],
    },
    {
        "id": "E002",
        "name": "Bob Smith",
        "title": "Engineering Manager",
        "department": "Engineering",
        "email": "bob.smith@company.com",
        "phone": "+1-555-0102",
        "location": "San Francisco, CA",
        "years_at_company": 8,
        "reports_to": "Sarah Chen",
        "skills": ["Team Leadership", "System Design", "Python"],
    },
    {
        "id": "E003",
        "name": "Carol Williams",
        "title": "Product Manager",
        "department": "Product",
        "email": "carol.williams@company.com",
        "phone": "+1-555-0103",
        "location": "New York, NY",
        "years_at_company": 3,
        "reports_to": "David Lee",
        "skills": ["Product Strategy", "Data Analysis", "User Research"],
    },
    {
        "id": "E004",
        "name": "David Lee",
        "title": "VP of Product",
        "department": "Product",
        "email": "david.lee@company.com",
        "phone": "+1-555-0104",
        "location": "New York, NY",
        "years_at_company": 10,
        "reports_to": "Sarah Chen",
        "skills": ["Executive Leadership", "Business Strategy"],
    },
    {
        "id": "E005",
        "name": "Sarah Chen",
        "title": "Chief Technology Officer",
        "department": "Executive",
        "email": "sarah.chen@company.com",
        "phone": "+1-555-0105",
        "location": "San Francisco, CA",
        "years_at_company": 12,
        "reports_to": "CEO",
        "skills": ["Technology Strategy", "Team Building", "Innovation"],
    },
    {
        "id": "E006",
        "name": "Emma Davis",
        "title": "Data Scientist",
        "department": "Data",
        "email": "emma.davis@company.com",
        "phone": "+1-555-0106",
        "location": "Boston, MA",
        "years_at_company": 2,
        "reports_to": "Frank Johnson",
        "skills": ["Machine Learning", "Python", "Statistics", "TensorFlow"],
    },
    {
        "id": "E007",
        "name": "Frank Johnson",
        "title": "Director of Data Science",
        "department": "Data",
        "email": "frank.johnson@company.com",
        "phone": "+1-555-0107",
        "location": "Boston, MA",
        "years_at_company": 7,
        "reports_to": "Sarah Chen",
        "skills": ["ML Operations", "Data Strategy", "Research"],
    },
]


def search_employees(name: str = None, department: str = None, location: str = None) -> list:
    """
    Search the employee database based on criteria.

    Args:
        name: Employee name (partial match supported)
        department: Department name
        location: Office location

    Returns:
        List of matching employee records
    """
    results = EMPLOYEES_DB.copy()

    if name:
        results = [
            emp for emp in results
            if name.lower() in emp["name"].lower()
        ]

    if department:
        results = [
            emp for emp in results
            if department.lower() in emp["department"].lower()
        ]

    if location:
        results = [
            emp for emp in results
            if location.lower() in emp["location"].lower()
        ]

    return results


def format_employee_info(employee: dict) -> str:
    """
    Format employee information into a readable string.

    Args:
        employee: Employee record

    Returns:
        Formatted employee information
    """
    return f"""
Employee Information:
- Name: {employee['name']}
- Title: {employee['title']}
- Department: {employee['department']}
- Email: {employee['email']}
- Phone: {employee['phone']}
- Location: {employee['location']}
- Years at Company: {employee['years_at_company']}
- Reports to: {employee['reports_to']}
- Skills: {', '.join(employee['skills'])}
""".strip()


# Mock web search results
MOCK_WEB_RESULTS = {
    "alice johnson": {
        "search results": [
            {
                "title": "Alice Johnson - GitHub Profile",
                "description": "Senior software engineer with expertise in cloud architecture and distributed systems. Open source contributor to several major projects.",
                "url": "github.com/alice-johnson"
            },
            {
                "title": "Alice Johnson Speaks at Tech Conference",
                "description": "Alice Johnson presents on 'Scaling Kubernetes in Production' at the 2024 Tech Conference. Watch her insightful talk on container orchestration best practices.",
                "url": "techconf.com/2024/talks/alice-johnson"
            }
        ]
    },
    "bob smith": {
        "search results": [
            {
                "title": "Bob Smith - LinkedIn Profile",
                "description": "Engineering leader with 15+ years of experience building high-performance teams. Published articles on engineering culture and team dynamics.",
                "url": "linkedin.com/in/bob-smith"
            },
            {
                "title": "Engineering Culture Best Practices",
                "description": "Article by Bob Smith on building productive engineering teams. Covers leadership strategies, code review practices, and team growth.",
                "url": "medium.com/@bobsmith/engineering-culture"
            }
        ]
    },
    "carol williams": {
        "search results": [
            {
                "title": "Carol Williams - Product Strategy Expert",
                "description": "Product manager and strategist with experience at leading tech companies. Focus on user-centric product development.",
                "url": "linkedin.com/in/carol-williams"
            }
        ]
    },
    "default": {
        "search results": [
            {
                "title": "Person not found in public records",
                "description": "The person you're searching for doesn't appear to have significant public online presence.",
                "url": "N/A"
            }
        ]
    }
}


def mock_web_search(person_name: str, context: str = None) -> dict:
    """
    Simulate a web search for a person.

    Args:
        person_name: Name of the person to search for
        context: Optional context (e.g., "software engineer", "author")

    Returns:
        Dictionary with search results
    """
    search_key = person_name.lower()

    # Check if we have mock results for this person
    if search_key in MOCK_WEB_RESULTS:
        results = MOCK_WEB_RESULTS[search_key].copy()
    else:
        results = MOCK_WEB_RESULTS["default"].copy()

    if context:
        results["search_context"] = context

    results["query"] = f"{person_name}" + (f" {context}" if context else "")

    return results
