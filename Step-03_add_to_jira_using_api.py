import requests
import json
import base64

# Jira configuration
JIRA_URL = "https://hcabuildingmaterials.atlassian.net"
JIRA_EMAIL = "vinayakdwarkobagaikwad@gmail.com"
API_TOKEN = "ATATT3xFfGF0SbuAsN_iS-IvEeudRstzNJ2lhC4490skZuU3LGcpEc5u54JcWdyo01FLIgwjO2JkRkWQmM27PzK07w6uCG9YGqxFlNsMH3vnFP50SG6Q_--RWOeVs3tS1ianHyga_7KCFXXV0eL2XiInoE697Pq6hCs-Mujx70DlKdXiiNarAgw=249C1E44"
PROJECT_KEY = "KAN"


def create_jira_session():
    """Create an authenticated session with Jira"""
    # Jira API authentication
    auth = (JIRA_EMAIL, API_TOKEN)

    # Create a session to maintain authentication
    session = requests.Session()
    session.auth = auth

    return session


def verify_authentication(session):
    """Verify authentication and user details"""
    try:
        # Try to get user details
        response = session.get(f"{JIRA_URL}/rest/api/3/myself")

        if response.status_code == 200:
            user_info = response.json()
            print("Authentication Successful!")
            print(f"Logged in as: {user_info.get('displayName', 'Unknown')}")
            print(f"Account ID: {user_info.get('accountId', 'N/A')}")
            return True
        else:
            print(f"Authentication Failed. Status Code: {response.status_code}")
            print(f"Response: {response.text}")
            return False
    except Exception as e:
        print(f"Error during authentication: {e}")
        return False


def create_jira_issue(session, summary, description, issue_type="Task"):
    """Create a Jira issue using an authenticated session"""
    url = f"{JIRA_URL}/rest/api/3/issue"

    payload = {
        "fields": {
            "project": {
                "key": "KAN"  # You can change this to match the project key of your Jira instance
            },
            "summary": summary,
            "description": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [
                            {
                                "type": "text",
                                "text": description
                            }
                        ]
                    }
                ]
            },
            "issuetype": {
                "name": issue_type
            }
        }
    }

    try:
        response = session.post(url, json=payload)

        if response.status_code == 201:
            print(f"Jira issue created successfully: {summary}")
            return response.json()
        else:
            print(f"Failed to create Jira issue.")
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.text}")
            return None

    except Exception as e:
        print(f"Error creating Jira issue: {e}")
        return None


def main():
    # Create an authenticated session
    session = create_jira_session()

    # Verify authentication
    # if verify_authentication(session):
    #     # Example: Create a test issue
    #     test_issue = create_jira_issue(
    #         session,
    #         summary="Test Issue from Python Script",
    #         description="This is a test issue created to verify Jira API connectivity."
    #     )
    # else:
    #     print("Cannot proceed with issue creation.")

    # read from a json and keep creating issue
    # Assuming you have a JSON file with summaries
    input_file_path = 'list.json'
    try:
        with open(input_file_path, 'r', encoding='utf-8') as f:
            summaries = json.load(f)
            for summary in summaries:
                create_jira_issue(
                    session,
                    summary=summary['summary'],
                    description=summary['description'],
                )
    except FileNotFoundError:
        print(f"File not found: {input_file_path}")
    except json.JSONDecodeError:
        print(f"Error decoding JSON from file: {input_file_path}")


if __name__ == "__main__":
    main()