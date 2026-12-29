# Password Manager: Backend

A FastAPI service that stores encrypted passwords and checks them against known data breaches. It is the backend for the [mobile app](https://github.com/ZP-Turk/PasswordManMobile), and its AWS infrastructure is in [tf-kub](https://github.com/ZP-Turk/tf-kub).

> **Lab project. Do not store real passwords in it.** API requests are not authenticated yet. See [Known limitations](#known-limitations).

## Why I built it

I built this to learn cloud and DevOps engineering by taking one application all the way from code to AWS. I started simple and added pieces over time: containers, a managed database, infrastructure as code, and a build pipeline with security scanning.

The AWS environment it ran in is shut down.

## What it does

- Sets up and verifies a master password, stored as a bcrypt hash
- Encrypts saved passwords with Fernet (AES-128-CBC with HMAC-SHA256) so they can be retrieved
- Checks a password against [Have I Been Pwned](https://haveibeenpwned.com/Passwords) when it is viewed. Only the first five characters of its SHA-1 hash leave the server.
- Records a rotation date for each password: 90 days if marked sensitive, 180 days otherwise

The repo also has a password generator (`recommender.py`) and SNS rotation reminders (`notifier.py`). Neither is connected to the API yet.

## How it was deployed

- Docker image stored in ECR and run on ECS (EC2)
- PostgreSQL on RDS
- Infrastructure managed with Terraform
- AWS CodeBuild pipeline, defined in `build.yml`:
  - **Bandit** scans the code and fails the build on medium or high severity findings
  - **pip-audit** reports vulnerable dependencies without failing the build
- **detect-secrets** runs as a pre-commit hook

## API

| Method | Route | Purpose |
|---|---|---|
| GET | `/master/check` | Is a master password set? |
| POST | `/master/setup` | Set the master password |
| POST | `/master/login` | Verify the master password |
| POST | `/passwords/add` | Save a password |
| GET | `/passwords/list` | List account names |
| GET | `/passwords/get/{account}` | Get a password and its breach status |

## Running it locally

You need Docker and a PostgreSQL database. Create an encryption key:

```
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Put these in a file named `pm.env` **outside this folder**, so it can't be committed or copied into the Docker image. If PostgreSQL runs on your own machine, Docker Desktop reaches it at `host.docker.internal`.

```
DB_HOST=
DB_NAME=
DB_USER=
DB_PASSWORD=
PASSWORD_ENCRYPTION_KEY=
```

Then build and run, keeping the port on your own machine:

```
docker build -t password-manager .
docker run --env-file ../pm.env -p 127.0.0.1:8000:8000 password-manager
```

API docs are at `http://localhost:8000/docs`.

## Known limitations

- **No authentication on the password routes.** `/master/login` checks the master password but doesn't issue a session or token, so anyone who can reach the API can read stored passwords. This is the next thing to fix.
- **No HTTPS.** Traffic was plain HTTP. A load balancer with an ACM certificate was put off because of cost.
- **One encryption key for everything,** passed in as an environment variable. It isn't derived from the master password.
- `/passwords/signin` is unfinished and returns an error.
- The test suite is only a placeholder.
