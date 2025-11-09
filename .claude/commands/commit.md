# Git Commit & Push

Execute a complete git workflow: add all changes, create a well-formatted commit, and push to remote.

## Workflow

1. **Check Git Status**: Show current changes
2. **Stage Changes**: Run `git add .`
3. **Create Commit**: Follow conventional commit guidelines
4. **Push**: Push to remote repository

---

## Commit Message Guidelines

### Conventional Commits Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types (Required)

- **feat**: New feature
- **fix**: Bug fix
- **docs**: Documentation only changes
- **style**: Code style changes (formatting, missing semicolons, etc.)
- **refactor**: Code change that neither fixes a bug nor adds a feature
- **perf**: Performance improvement
- **test**: Adding or updating tests
- **chore**: Maintenance tasks (build, dependencies, configs)
- **ci**: CI/CD pipeline changes
- **build**: Build system or external dependencies

### Subject Line Rules (Required)

✅ **DO:**
- Use imperative mood ("Add feature" not "Added feature")
- Keep it under 50 characters
- Start with lowercase (after type)
- Don't end with a period
- Be specific and descriptive

❌ **DON'T:**
- Use past tense
- Be vague ("fix stuff", "update code")
- Include implementation details in subject

### Body (Optional but Recommended)

- Explain **what** and **why**, not **how**
- Wrap lines at 72 characters
- Separate from subject with blank line
- Use bullet points for multiple changes

### Footer (Optional)

- Reference issues: `Fixes #123`, `Closes #456`
- Breaking changes: `BREAKING CHANGE: description`
- Co-authors: `Co-authored-by: Name <email>`

---

## Examples

### ✅ GOOD Examples

```
feat(optimizer): add GPU acceleration support

Implement cuML-based surrogate model for faster parameter evaluation.
This reduces optimization time by 80% when GPU is available.

- Add GPU detection in optimizer initialization
- Implement fallback to CPU when GPU unavailable
- Add configuration option for gpu_acceleration

Fixes #42
```

```
fix(data-fetcher): prevent Binance rate limit errors

Reduce request rate from 10/sec to 8/sec and add exponential backoff.
This prevents IP bans during large data fetches.

Fixes #57
```

```
docs: update installation instructions for CUDA 12.x

Add troubleshooting section for cuML installation issues.
```

```
refactor(strategy): simplify indicator calculation logic

Extract ATR calculation into helper function to reduce code duplication
and improve readability.
```

```
chore: update dependencies to latest versions

Update FastAPI to 0.109.0 and pydantic to 2.5.3 for security patches.
```

### ❌ BAD Examples

```
# Too vague
fix: fixed bugs

# Past tense
feat: added new feature

# Implementation details in subject
fix: changed line 42 in optimizer.py to use different variable name

# No type prefix
Updated the README file

# Too long subject
feat(backend): add new feature that allows users to configure all the settings they need for optimization including GPU
```

---

## Best Practices

1. **Commit Often**: Small, focused commits are better than large ones
2. **One Concept Per Commit**: Each commit should represent one logical change
3. **Test Before Commit**: Ensure code works before committing
4. **Review Changes**: Check `git status` and `git diff` before committing
5. **Write for Others**: Assume someone will read this in 6 months
6. **Reference Issues**: Link commits to issue tracker when applicable

---

## Execution Instructions

Please execute the following git workflow:

1. Run `git status` to show what changes will be committed
2. Run `git add .` to stage all changes
3. Ask me for a commit message or suggest one based on the changes
4. Create the commit following conventional commit format
5. Push to the remote repository
6. Confirm success

If there are no changes to commit, inform me.
If there are any errors (e.g., merge conflicts, authentication issues), report them clearly.

**IMPORTANT**: Before committing, show me:
- What files have changed
- A suggested commit message based on the changes
- Ask for confirmation or allow me to modify the message
