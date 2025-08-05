import git
import re
import os
from datetime import datetime

def get_user_input_tags():
    tags = input("Enter the list of tags (comma-separated): ").split(',')
    return [tag.strip() for tag in tags]

def get_commits_between_tags(repo, start_tag, end_tag):
    try:
        commits = list(repo.iter_commits(f"{start_tag}..{end_tag}"))
        return commits
    except Exception as e:
        print(f"Error getting commits between {start_tag} and {end_tag}: {e}")
        return []

def get_changed_files(commit):
    added = []
    updated = []
    if commit.parents:
        diff = commit.diff(commit.parents[0])
        for change in diff:
            if change.change_type == 'A':
                added.append(change.b_path)
            elif change.change_type in ['M', 'R']:
                updated.append(change.b_path)
    else:
        # For the first commit
        for item in commit.tree:
            added.append(item.path)
    return added, updated

def extract_variables(file_path):
    variables = set()
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
            # Find variables in format ${variable}
            found_vars = re.findall(r'\${(\w+)}', content)
            variables.update(found_vars)
    except Exception as e:
        print(f"Error reading file {file_path}: {e}")
    return variables

def generate_readme(tags, repo_path='.'):
    repo = git.Repo(repo_path)
    readme_content = ["# Change Log\n"]
    readme_content.append(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    for i in range(len(tags) - 1):
        start_tag = tags[i]
        end_tag = tags[i + 1]
        readme_content.append(f"\n## Changes from {start_tag} to {end_tag}\n")

        commits = get_commits_between_tags(repo, start_tag, end_tag)
        all_added = set()
        all_updated = set()

        for commit in commits:
            added, updated = get_changed_files(commit)
            all_added.update(added)
            all_updated.update(updated)

        # Remove any files that were added and then updated
        all_updated = all_updated - all_added

        if all_added:
            readme_content.append("\n### Added Files\n")
            for file_path in sorted(all_added):
                readme_content.append(f"- {file_path}\n")
                variables = extract_variables(file_path)
                if variables:
                    readme_content.append("  Variables:\n")
                    for var in sorted(variables):
                        readme_content.append(f"  - ${var}\n")

        if all_updated:
            readme_content.append("\n### Updated Files\n")
            for file_path in sorted(all_updated):
                readme_content.append(f"- {file_path}\n")
                variables = extract_variables(file_path)
                if variables:
                    readme_content.append("  Variables:\n")
                    for var in sorted(variables):
                        readme_content.append(f"  - ${var}\n")

    with open('ReadMe.md', 'w', encoding='utf-8') as f:
        f.write(''.join(readme_content))

if __name__ == "__main__":
    tags = get_user_input_tags()
    if len(tags) < 2:
        print("Please provide at least two tags")
    else:
        generate_readme(tags)