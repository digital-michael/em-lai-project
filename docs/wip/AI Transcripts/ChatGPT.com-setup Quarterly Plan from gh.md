Using GitHub's gh command, show me how to create a new repo. Assume I am logged in already.

Here’s the simplest way to create a new repository using the GitHub CLI (gh):

🚀 Basic command
gh repo create <repo-name>

This launches an interactive prompt where you choose:

Public or private
Whether to add a README, .gitignore, license, etc.
⚡ Non-interactive (fully specified)
gh repo create my-new-repo \
  --public \
  --description "My awesome project" \
  --clone
Common flags:
--public or --private → visibility
--description "..." → repo description
--clone → clones the repo locally after creation
--add-readme → initializes with a README
--gitignore <template> → e.g. Node, Python
--license <type> → e.g. mit, apache-2.0
📁 Create from current directory

If you're already inside a project folder:

gh repo create my-new-repo --source=. --remote=origin --push

This will:

Create the repo on GitHub
Link it as origin
Push your current code
🧠 Example (real-world)
gh repo create portfolio-site \
  --private \
  --add-readme \
  --gitignore Node \
  --license mit \
  --clone

If you want, I can show how to set a default org, automate naming, or hook this into a script.