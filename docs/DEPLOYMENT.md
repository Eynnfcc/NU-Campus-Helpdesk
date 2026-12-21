# Deployment

Live site: http://38.242.151.173:8095/ (admin dashboard: `/admin.html`)

## How it works

Every merge into `main` updates the live site automatically:

1. GitHub Actions runs the tests (`.github/workflows/tests.yml`, job `test`).
2. If they pass, the `deploy` job logs into the server over SSH and runs
   [`scripts/deploy.sh`](../scripts/deploy.sh), which:
   - backs up `data/tickets.json` and `data/users.json` to `~/helpdesk-backups/`
   - replaces the code with the latest `main` (edits made by hand on the server are dropped)
   - puts the data back
   - installs the requirements in `.venv`
   - creates the admin account from the `ADMIN_EMAIL` / `ADMIN_PASSWORD` secrets,
     or updates its password if it already exists
   - restarts the site on port 8095 and checks that `/health` answers

You can see each run in the repo's **Actions** tab: `test` ✅ then `deploy` ✅.
A pull request only runs the tests. Deploys happen only from `main`.

## One-time setup (done by whoever has the server login)

### 1. Create a key for GitHub on the server

Log into the server, then:

```bash
ssh-keygen -t ed25519 -f ~/.ssh/github_deploy -N "" -C "github-deploy"
cat ~/.ssh/github_deploy.pub >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
cat ~/.ssh/github_deploy
```

The last command prints the private key (from `-----BEGIN` to `-----END`,
both lines included). Copy it for step 2. After saving it in GitHub, delete
the copy on the server: `rm ~/.ssh/github_deploy`.

Also note the full path of the project folder: run `pwd` inside it.

### 2. Add the secrets in GitHub

Repo **Settings → Secrets and variables → Actions → New repository secret**:

| Name | Value |
|---|---|
| `SERVER_HOST` | `38.242.151.173` |
| `SERVER_USER` | the user you log in with (for example `root`) |
| `SERVER_SSH_KEY` | the private key from step 1 |
| `SERVER_APP_DIR` | the project folder path from `pwd` |

Until these are set, the `deploy` job skips itself and does nothing.

Also add the admin account's secrets. The repo owner can do this, no server
access needed:

| Name | Value |
|---|---|
| `ADMIN_EMAIL` | the admin's email, for example `admin@nu.edu.eg` |
| `ADMIN_PASSWORD` | the admin's password (at least 8 characters) |

### 3. Run the first deploy

Repo **Actions** tab → latest run on `main` → **Re-run all jobs**.
(Or merge any PR into `main`.)

### 4. The admin account

The simplest way, with no server access and no secrets: when the site starts,
it sets up the admin from `backend/admin_account.json`. That file holds the
admin's email and a **hash** of the password, never the password itself.

To create it or change the admin password, on your laptop:

```bash
python -m backend.create_admin --write-file
```

It asks for the new password (at least 12 characters, because the hash is in
a public repo). Commit `backend/admin_account.json`, open a PR and merge it.
After the deploy, log in at `/admin.html` with that email and password.

The `ADMIN_EMAIL` / `ADMIN_PASSWORD` secrets also work, but only if the server
runs `scripts/deploy.sh`.

Admins still cannot sign up from the website: sign-up always makes a student.

## Notes

- The token secret is kept in `.secret_key` on the server (not in git). It is
  created on the first deploy and reused, so users stay logged in after a deploy.
- Server output is in `logs/server.log` in the project folder.
- If the site was started some other way before (for example a systemd service
  or Docker), stop that first, so it does not fight the deploy over port 8095.
