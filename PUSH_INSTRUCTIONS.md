# How to Push to GitHub

GitHub no longer accepts passwords for Git operations. You need a **Personal Access Token (PAT)**.

## Quick Steps:

### 1. Create a Personal Access Token

1. Go to: https://github.com/settings/tokens
2. Click **"Generate new token"** → **"Generate new token (classic)"**
3. **Name**: `boinc-web-dashboard` (or any name you like)
4. **Expiration**: Choose your preference (90 days, 1 year, or no expiration)
5. **Select scopes**: Check **`repo`** (this gives full repository access)
6. Click **"Generate token"** at the bottom
7. **COPY THE TOKEN IMMEDIATELY** - you won't see it again!

### 2. Push Using the Token

When you run `git push`, use:
- **Username**: `adampaulsen`
- **Password**: Paste your Personal Access Token (not your GitHub password)

```bash
cd ~/git/boinc-web-dashboard
git push -u origin main
```

### 3. Alternative: Store Token in Git Credential Helper (Optional)

To avoid entering the token every time:

```bash
# Store credentials
git config --global credential.helper store

# Then push (enter token once, it will be saved)
git push -u origin main
```

The token will be saved in `~/.git-credentials`

### 4. Alternative: Use SSH Instead

If you prefer SSH (no token needed):

```bash
# Update remote to use SSH
cd ~/git/boinc-web-dashboard
git remote set-url origin git@github.com:adampaulsen/boinc-web-dashboard.git

# Make sure you have SSH key set up on GitHub
# Then push
git push -u origin main
```

## Important Notes:

- **Never commit tokens to the repository**
- Tokens are like passwords - keep them secret
- If you lose a token, revoke it and create a new one
- For public repos, consider using fine-grained tokens with minimal permissions

## Current Status:

✅ Repository ready at: ~/git/boinc-web-dashboard
✅ Remote configured: https://github.com/adampaulsen/boinc-web-dashboard
✅ Branch: main
⏳ Waiting for authentication to push
