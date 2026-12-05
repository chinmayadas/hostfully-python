# Releasing hostfully-python

Releases are published by GitHub Actions ([`.github/workflows/release.yml`](.github/workflows/release.yml))
using PyPI **Trusted Publishing**: PyPI trusts that one workflow in this
repository, so no PyPI password or API token is ever stored anywhere.

Each release goes: build and test → **TestPyPI** → install check → *your
approval* → **PyPI**.

---

## One-time setup

You need accounts on both PyPI and TestPyPI. They are separate sites with
separate accounts.

### 1. Create your PyPI account

1. Go to <https://pypi.org/account/register/>.
2. Choose a username and a strong, unique password (a password manager is best).
3. Confirm your email address from the email PyPI sends you.

### 2. Turn on two-factor authentication on PyPI (required)

1. Sign in and open **Account settings**: <https://pypi.org/manage/account/>.
2. Under **Two factor authentication (2FA)**, add either:
   - an **authentication app** (TOTP, such as 1Password, Google Authenticator or Authy), or
   - a **security device** (a hardware key or passkey).
3. Download and safely store the **recovery codes** PyPI shows you. Without
   them, losing your 2FA device can lock you out of the project.

Do **not** create an API token; the release workflow doesn't need one.

### 3. Register the pending trusted publisher on PyPI

This reserves the project name and tells PyPI which workflow may publish it.

1. Open <https://pypi.org/manage/account/publishing/>.
2. Under **Add a new pending publisher**, choose the **GitHub** tab and enter exactly:

   | Field | Value |
   | --- | --- |
   | PyPI Project Name | `hostfully-python` |
   | Owner | `chinmayadas` |
   | Repository name | `hostfully-python` |
   | Workflow name | `release.yml` |
   | Environment name | `pypi` |

3. Click **Add**. The pending publisher turns into the project's normal
   trusted publisher when the first release is uploaded.

### 4. Do the same on TestPyPI

1. Register at <https://test.pypi.org/account/register/> and confirm your email.
2. Turn on 2FA and save the recovery codes, as in step 2
   (<https://test.pypi.org/manage/account/>).
3. Open <https://test.pypi.org/manage/account/publishing/> and add a pending
   GitHub publisher with the same values as above, **except**:

   | Field | Value |
   | --- | --- |
   | Environment name | `testpypi` |

### 5. Create the GitHub environments

In the repository: **Settings → Environments → New environment**.

**`testpypi`**
1. Name it `testpypi` and click **Configure environment**.
2. Under **Deployment branches and tags**, choose **Selected branches and tags** and add:
   - branch rule `main` (for dry runs), and
   - tag rule `v*` (for releases).
3. **Save protection rules**.

**`pypi`**
1. Name it `pypi` and click **Configure environment**.
2. Tick **Required reviewers** and add yourself (`chinmayadas`).
   Leave **Prevent self-review** unticked, since you are the only maintainer.
3. Under **Deployment branches and tags**, choose **Selected branches and tags**
   and add the tag rule `v*`.
4. **Save protection rules**.

Nothing can be uploaded to PyPI without your approval in this environment.

### 6. Protect release tags (recommended)

**Settings → Rules → Rulesets → New ruleset → New tag ruleset**:
- Name: `protect-release-tags`, Enforcement status: **Active**.
- Target tags: **Add target → Include by pattern** → `v*`.
- Tick **Restrict updates** and **Restrict deletions**.

A published version tag then can't be moved or deleted.

---

## Releasing a version

1. **Prepare the release on `main`** (through a pull request, as usual):
   - Set the version in `src/hostfully/__init__.py` (`__version__ = "X.Y.Z"`).
   - In `CHANGELOG.md`, add the release date to the version heading.
2. **Optional dry run:** **Actions → Release → Run workflow** on `main`. It
   builds, tests, uploads to TestPyPI and checks the install, but never
   touches PyPI. Check the result at <https://test.pypi.org/project/hostfully-python/>.
3. **Create the GitHub release:** **Releases → Draft a new release**.
   - **Choose a tag:** type `vX.Y.Z` (it must match `__version__`; the
     workflow fails otherwise) and create it on `main`.
   - **Title:** `X.Y.Z`. Paste the version's section of `CHANGELOG.md` as the notes.
   - Click **Publish release**.
4. **Watch the workflow:** **Actions → Release**. It builds and tests,
   publishes to TestPyPI, installs from TestPyPI, then waits at
   **Publish to PyPI**.
5. **Approve:** click **Review deployments**, tick `pypi`, and **Approve and deploy**.
6. **Verify:**
   - <https://pypi.org/project/hostfully-python/> shows the new version, and its
     files show **Verified details** (the build attestation).
   - `pip install hostfully-python==X.Y.Z` works in a fresh environment.

### If something goes wrong

- **Tests or the tag check fail:** nothing was uploaded. Fix it on `main`,
  delete the GitHub release and its tag, and release again.
- **The PyPI upload fails after TestPyPI succeeded:** re-run the failed job
  from the Actions page once the cause is fixed.
- **A broken version reached PyPI:** PyPI never accepts the same version
  twice. *Yank* it (project page → **Manage → Releases → Options → Yank**) so
  new installs skip it, then release a fixed version (e.g. `X.Y.Z+1`).
