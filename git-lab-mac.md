# Git hands-on lab: creating your automation repository and first pull request (macOS)

**Session:** Git 101

**Prerequisite:** macOS, Git (included with Xcode Command Line Tools), Visual Studio Code and a GitHub account (all set up in the pre-work)

**Before you start:** Complete the Python hands-on lab. You'll need the files in your `python-101-lab` folder.

---

## What you'll do

By the end of this lab you'll have:

1. Created **one repository** that will hold **both UI and API automation** for the rest of the workshop
2. Set up the folder structure, with `tests/ui` and `tests/api`
3. Pushed your Python exercise to GitHub as your first commit
4. Raised a **pull request**, had it reviewed by your partner and merged it

You'll work in **pairs**. Each person creates their **own** repository, and you'll review each other's pull request.

---

## 1. Key Git concepts

| Term | What it means | Testing analogy |
|---|---|---|
| **Repository (repo)** | A project folder whose full history is tracked by Git | A test project with its complete change history |
| **Commit** | A saved snapshot of your changes, with a message explaining why | A checkpoint you can always return to |
| **Branch** | A separate line of work, so changes don't affect `main` until they're ready | A test environment separate from production |
| **Remote** | The copy of the repo on GitHub, usually called `origin` | The shared, central copy everyone works from |
| **Clone** | Download a repo from GitHub to your laptop | Pulling down a test project to work on |
| **Push** | Send your commits from your laptop to GitHub | Publishing your work |
| **Pull** | Bring the latest changes from GitHub to your laptop | Getting the latest version |
| **Pull request (PR)** | A request to merge a branch into `main`, with a review step | A peer review before changes are accepted |

### The basic workflow

```
Edit files  →  git add  →  git commit  →  git push  →  Pull request  →  Review  →  Merge
(working)      (stage)     (snapshot)     (upload)     (ask)            (check)    (accept)
```

**Staging** (`git add`) lets you choose exactly which changes go into the next commit, like selecting which test results to include in a report.

---

## 2. Create the repository on GitHub

1. Sign in to [https://github.com](https://github.com).
2. In the upper-right corner, click **+** and select **New repository**.
3. Fill in the form:

   | Field | What to enter |
   |---|---|
   | **Owner** | Your own username |
   | **Repository name** | `playwright-automation` |
   | **Description** | `UI and API test automation with Playwright and Python` |
   | **Visibility** | **Private**, unless the trainer tells you otherwise |
   | **Add README** | Turn **on** |
   | **Add .gitignore** | Select the **Python** template |

4. Click **Create repository**.

You now have a repository with two files: `README.md` and `.gitignore`.

### Why the Python `.gitignore` template matters

A `.gitignore` file lists files Git should **never** track. GitHub's Python template already includes folders such as `__pycache__/` (created when Python runs your code), `.pytest_cache/` (created by pytest) and `.venv` (the virtual environment you'll create in tomorrow's session). These are generated on each laptop and should never be committed. You'll see this in action later.

> The GitHub page layout may look slightly different from these steps, as GitHub updates its interface from time to time. The field names will be the same or very similar.

---

## 3. Clone the repository to your laptop

### 3.1 Choose where to keep your code

We'll keep all workshop code in a `repos` folder inside your home folder (for example, `/Users/yourname/repos`, written as `~/repos`).

> **Why not Documents or Desktop?** If **iCloud Drive** has "Desktop & Documents Folders" turned on, those folders are synced to iCloud. Sync can interfere with Git's internal files, so it's safer to keep repositories in a folder that isn't synced.

Open **Terminal** (press `Cmd+Space`, type "Terminal", press Enter) and run:

```bash
mkdir -p ~/repos
cd ~/repos
```

### 3.2 Copy the clone URL

1. On your repository's GitHub page, click the green **Code** button.
2. Make sure the **HTTPS** tab is selected.
3. Click the copy icon next to the URL. It looks like `https://github.com/your-username/playwright-automation.git`.

### 3.3 Clone

Run this, pasting your own URL:

```bash
git clone https://github.com/your-username/playwright-automation.git
```

Because the repository is private, a sign-in prompt should appear. Choose to sign in **with your browser**, complete the sign-in, and return to Terminal. macOS stores your credentials in **Keychain**, so you only need to do this once.

Then move into the new folder and open it in VS Code:

```bash
cd playwright-automation
code .
```

The `.` means "the current folder". If VS Code asks whether you trust the authors of the files in this folder, click **Yes, I trust the authors**.

> If you see `command not found: code`, open VS Code, press `Cmd+Shift+P`, type **Shell Command: Install 'code' command in PATH** and run it. Then close Terminal, open a new one and try again.

✅ **Checkpoint:** VS Code's Explorer panel shows `README.md` and `.gitignore`.

---

## 4. Add the folder structure and your Python exercise

From now on, use VS Code's built-in terminal (**Terminal → New Terminal**). It opens in your repository folder automatically.

### 4.1 Check the starting point

```bash
git status
```

You should see:

```
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
```

**Make `git status` a habit.** Run it before and after every Git command, as it always tells you where you are.

### 4.2 Create the folders

```bash
mkdir -p tests/ui tests/api exercises/python-101
git status
```

Notice `git status` still says **nothing to commit**. That's because **Git doesn't track empty folders**, only files.

### 4.3 Add placeholder files so Git tracks the empty folders

The common convention is an empty file called `.gitkeep`:

```bash
touch tests/ui/.gitkeep tests/api/.gitkeep
```

These folders will hold your real tests from later sessions, and you can delete the `.gitkeep` files then.

### 4.4 Copy in your Python exercise

Copy the five `.py` files from your `python-101-lab` folder into `exercises/python-101`.

Open your `python-101-lab` folder in Finder, select the five `.py` files, then drag them onto the `exercises/python-101` folder in VS Code's Explorer panel.

Your project should now look like this:

```
playwright-automation/
├── .gitignore
├── README.md
├── exercises/
│   └── python-101/
│       ├── self_check.py
│       ├── step1.py
│       ├── step2.py
│       ├── step3.py
│       └── user_validator.py
└── tests/
    ├── api/
    │   └── .gitkeep
    └── ui/
        └── .gitkeep
```

### 4.5 See `.gitignore` working

Run your self-check from inside the repository:

```bash
cd exercises/python-101
python3 self_check.py
cd ../..
```

> Use the same Python version you used in the Python lab. If you installed a specific version, you can call it directly, for example `python3.14 self_check.py`.

It should print `All self-checks passed`. Running it also creates a `__pycache__` folder inside `exercises/python-101`, which you can see in VS Code's Explorer.

Now run:

```bash
git status
```

You'll see something like:

```
On branch main
Your branch is up to date with 'origin/main'.

Untracked files:
  (use "git add <file>..." to include in what will be committed)
        exercises/
        tests/

nothing added to commit but untracked files present (use "git add" to track)
```

**Untracked** means Git can see the files but isn't tracking them yet. You'll see in the next step that `__pycache__` is never included, because `.gitignore` excludes it.

### 4.6 Stage, commit and push

> **Mac only: `.DS_Store` files.** Finder creates hidden `.DS_Store` files in folders you open. The Python `.gitignore` template doesn't exclude them, so they may show up as untracked. Tell Git to ignore them on your whole Mac, once:
>
> ```bash
> echo ".DS_Store" >> ~/.gitignore_global
> git config --global core.excludesfile ~/.gitignore_global
> ```

**Stage** the changes:

```bash
git add .
git status --short
```

The `--short` option gives a compact list. You should see:

```
A  exercises/python-101/self_check.py
A  exercises/python-101/step1.py
A  exercises/python-101/step2.py
A  exercises/python-101/step3.py
A  exercises/python-101/user_validator.py
A  tests/api/.gitkeep
A  tests/ui/.gitkeep
```

`A` means **added** (staged). Notice there's no `__pycache__` in the list.

**Commit** with a clear message:

```bash
git commit -m "Add project structure and Python 101 exercise"
```

You should see a summary showing **7 files changed**.

**Push** to GitHub:

```bash
git push
```

View your history:

```bash
git log --oneline
```

You'll see two commits: your new one at the top, and **Initial commit** (created by GitHub with the README and `.gitignore`) below it. Press `q` if the output doesn't close by itself.

### Writing good commit messages

| ❌ Unhelpful | ✅ Helpful |
|---|---|
| `update` | `Add email validation to user validator` |
| `fix` | `Fix KeyError when age field is missing` |
| `changes` | `Add project structure and Python 101 exercise` |

A good message completes the sentence: *"If applied, this commit will..."*

✅ **Checkpoint:** Refresh your repository on GitHub. You should see the `exercises` and `tests` folders.

---

## 5. Make a change on a branch and raise a pull request

In real teams, nobody changes `main` directly. Changes go on a **branch** and are reviewed in a **pull request** first.

### 5.1 Give your partner access to your repository

Your partner needs access to review your pull request.

1. On your repository's GitHub page, click **Settings**.
2. In the left sidebar, click **Collaborators** (under **Access**).
3. Click **Add people**, start typing your partner's GitHub username, and click their name in the list.
4. Click **Add *name* to playwright-automation**.
5. Your partner accepts the invitation from the email GitHub sends them.

Do this for each other.

### 5.2 Create a branch

```bash
git switch -c docs/describe-project-structure
```

`git switch -c` creates a new branch and switches to it. The `docs/` prefix is a common naming convention to show what kind of change it is. You'll also see prefixes such as `feature/`, `fix/` and `test/`.

Check where you are:

```bash
git branch
```

The branch marked with `*` is your current branch.

### 5.3 Make your change

Open `README.md` in VS Code and replace its contents with:

````markdown
# playwright-automation

UI and API test automation with Playwright and Python.

## Project structure

```
exercises/python-101/   Python 101 hands-on exercise
tests/ui/               UI automation tests (Playwright)
tests/api/              API automation tests (Playwright)
```

## Owner

Your Name
````

Replace `Your Name` with your own name and save the file (`Cmd+S`).

See exactly what changed:

```bash
git diff
```

Lines starting with `+` were added and lines starting with `-` were removed. Press `q` to exit if the output fills the screen.

### 5.4 Commit and push the branch

```bash
git add README.md
git commit -m "Describe project structure in README"
git push -u origin docs/describe-project-structure
```

The `-u` option links your local branch to the one on GitHub, so next time a plain `git push` is enough.

### 5.5 Open the pull request

1. Go to your repository on GitHub. A banner should show your branch with a **Compare & pull request** button. Click it.
   - If the banner isn't there, go to the **Pull requests** tab, click **New pull request**, set **base** to `main` and **compare** to `docs/describe-project-structure`.
2. Check the title. It defaults to your commit message.
3. In the description, explain **what** you changed and **why**. For example:
   > Adds a project structure section to the README so new team members understand where UI tests, API tests and exercises live.
4. In the right-hand sidebar, click **Reviewers** and select your partner.
5. Click **Create pull request**.

✅ **Checkpoint:** Your pull request is open, and your partner is listed as a reviewer.

---

## 6. Review, merge and sync

### 6.1 Review your partner's pull request

Swap roles: now you're the reviewer.

1. Open your partner's repository and go to the **Pull requests** tab, or find the review request in your GitHub notifications.
2. Open their pull request and click the **Files changed** tab.
3. Read the changes. Is the description clear? Does the README make sense?
4. Hover over any line and click the **+** icon to leave a comment. Try leaving one constructive comment, such as a question or a suggestion.
5. Click **Review changes** (or **Submit review**), select **Approve**, and submit.

> **Reviewing is a testing skill.** You're checking someone else's work against expectations, which is exactly what you'll do when reviewing automation code later.

### 6.2 Merge your own pull request

Once your partner has approved:

1. Go to your pull request's **Conversation** tab.
2. Click **Merge pull request**, then **Confirm merge**.
3. Click **Delete branch**. The branch's work is now part of `main`, so the branch is no longer needed.

### 6.3 Bring your laptop up to date

Your laptop doesn't know about the merge yet. Switch back to `main` and pull the latest changes:

```bash
git switch main
git pull
```

You should see `README.md` listed as updated.

Delete your local copy of the branch, since it's been merged:

```bash
git branch -d docs/describe-project-structure
```

Check your history:

```bash
git log --oneline
```

You'll now see your README commit and a **Merge pull request** commit.

✅ **Checkpoint:** Your `README.md` in VS Code shows the new project structure section, and `git status` says `nothing to commit, working tree clean`.

🎉 **Well done.** You've completed the full workflow that professional teams use every day.

---

## Optional: the same workflow in VS Code

Everything you did with commands can also be done in VS Code's **Source Control** panel (the branching icon on the left sidebar, or `Ctrl+Shift+G`). There you can stage files with **+**, type a commit message and commit, and sync with GitHub.

We learned the commands first because they show exactly what Git is doing, and they're what you'll see in GitHub Actions logs on GitHub Actions lab. Use whichever you're comfortable with afterwards.

---

## Command cheat sheet

| Command | What it does |
|---|---|
| `git status` | Shows the current branch and what has changed. Run it often |
| `git clone <url>` | Downloads a repository from GitHub |
| `git add <file>` or `git add .` | Stages a file, or all changes in the current folder |
| `git commit -m "message"` | Saves a snapshot of staged changes |
| `git push` | Sends commits to GitHub |
| `git push -u origin <branch>` | Pushes a new branch for the first time |
| `git pull` | Gets the latest changes from GitHub |
| `git switch -c <branch>` | Creates a new branch and switches to it |
| `git switch <branch>` | Switches to an existing branch |
| `git branch` | Lists local branches and marks the current one with `*` |
| `git branch -d <branch>` | Deletes a local branch that has been merged |
| `git diff` | Shows changes that haven't been staged yet |
| `git log --oneline` | Shows commit history, one line per commit |

### macOS terminal commands used in this lab

| Command | What it does |
|---|---|
| `mkdir -p <folders>` | Creates folders, including parent folders. No error if they already exist |
| `touch <file>` | Creates an empty file |
| `cd <folder>` | Moves into a folder (`cd ..` goes up one level) |
| `ls -R` | Lists files and folders, including subfolders |
| `code .` | Opens the current folder in VS Code |

---

## Troubleshooting

| Problem | What to try |
|---|---|
| `fatal: not a git repository` | You're in the wrong folder. Run `cd ~/repos/playwright-automation` and try again |
| `Author identity unknown` when committing | Your name and email aren't configured. Repeat the Git configuration step in the pre-work guide |
| First `git` command opens a prompt to install developer tools | Click **Install** to install the Xcode Command Line Tools, wait for it to finish, then run your command again |
| No sign-in window appears, or authentication fails | Close Terminal, open a new one and try again. If it still fails, open **Keychain Access**, search for `github.com`, delete the old entry and try again. If it still fails, ask the trainer |
| `command not found: code` | In VS Code, press `Cmd+Shift+P` and run **Shell Command: Install 'code' command in PATH**, then open a new Terminal |
| `command not found: python` | On macOS, use `python3` instead of `python` |
| `git push` is rejected with a message about fetching first | GitHub has changes you don't have locally. Run `git pull`, then `git push` again |
| `__pycache__` appears in `git status` | Check that `.gitignore` exists in the repository root and contains `__pycache__/` |
| `.DS_Store` appears in `git status` | Run the global ignore commands in section 4.6 |
| `git diff` output won't close | Press `q` |
| `error: the branch ... is not fully merged` when deleting a branch | The pull request hasn't been merged yet, or you haven't run `git pull` on `main`. Check on GitHub first |
| Can't see the **Settings** tab on GitHub | You may be looking at your partner's repository. Settings only appears on repositories you own or administer |

---

## Official references

| Topic | Official documentation |
|---|---|
| Creating a new repository | [https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository) |
| Cloning a repository | [https://docs.github.com/en/repositories/creating-and-managing-repositories/cloning-a-repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/cloning-a-repository) |
| Ignoring files | [https://docs.github.com/en/get-started/git-basics/ignoring-files](https://docs.github.com/en/get-started/git-basics/ignoring-files) |
| Inviting collaborators | [https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/inviting-collaborators-to-a-personal-repository](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/inviting-collaborators-to-a-personal-repository) |
| Creating a pull request | [https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/creating-a-pull-request](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/creating-a-pull-request) |
| Reviewing a pull request | [https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/reviewing-proposed-changes-in-a-pull-request](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/reviewing-proposed-changes-in-a-pull-request) |
| Merging a pull request | [https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/incorporating-changes-from-a-pull-request/merging-a-pull-request](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/incorporating-changes-from-a-pull-request/merging-a-pull-request) |
| Git reference manual | [https://git-scm.com/docs](https://git-scm.com/docs) |
