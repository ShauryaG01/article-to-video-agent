#!/usr/bin/env bash
# Usage: scripts/push_to_github.sh <github-username> [repo-name]   (needs the GitHub CLI, logged in with `gh auth login`)
set -e
repo=${2:-article-to-video-agent}
gh repo create "$1/$repo" --private --source . --remote origin --push
echo "Private repo created. Make it public or add reviewers in GitHub settings when ready."
