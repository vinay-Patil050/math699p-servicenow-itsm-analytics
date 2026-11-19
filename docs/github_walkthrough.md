# Beginner-friendly GitHub instructions (Windows)

A **GitHub repository** is an online project folder with version history. You should share its web link with Nick, not a download from your personal PC.

## Fastest beginner path: GitHub Desktop

1. Visit https://github.com and create an account (or log in).
2. Visit https://desktop.github.com/ and install **GitHub Desktop**.
3. Download the `699P_ServiceNow_ITSM_Project.zip` package shared in ChatGPT and use **Extract All** in Windows File Explorer.
4. Open GitHub Desktop and sign in using **File > Options > Accounts**.
5. Select **File > Add local repository**. Choose your extracted `699P_ServiceNow_ITSM_Project` folder.
6. If GitHub Desktop says the folder is not a Git repository, click **Create a repository here**, keep the project folder selected, and create it.
7. Check that `.gitignore` is present and that the real UCI CSV is NOT in the changed-file list.
8. Enter a commit summary such as `Initial 699P project scaffold` and click **Commit to main**.
9. Click **Publish repository**. Name it `math699p-servicenow-itsm-analytics`.
10. For coursework in progress, **keep it private initially**. Click **Publish Repository**.
11. To let Nick view a private repo, use **Settings > Collaborators / Collaborators and teams** to invite his GitHub username (ask him for it), OR make the repo public only if he approves. A private repository URL by itself does not grant access.
12. Copy the repository URL from GitHub.com and paste it into the check-in form's Resource Repository field.
13. When you modify files, return to GitHub Desktop: write a commit summary, **Commit to main**, then **Push origin**.

## Quick update vocabulary

- **Repository:** your project folder + history.
- **Commit:** saved checkpoint.
- **Push:** send saved changes from your computer to GitHub.
- **README:** landing page that explains the project.
- **.gitignore:** a list of files you should *not* upload (like big CSV files, secrets, and generated outputs).

Official documentation: https://docs.github.com/en/desktop/adding-and-cloning-repositories/adding-an-existing-project-to-github-using-github-desktop
