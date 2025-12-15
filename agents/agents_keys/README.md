# Private Keys Directory

This directory stores private/public key pairs for agent authentication.

## Required Files

Generate RSA key pairs for each agent:

```bash
# Email agent keys
ssh-keygen -t rsa -b 2048 -m PEM -f email_agent_private.pem -N ""
ssh-keygen -f email_agent_private.pem -e -m PEM > email_agent_public.pem

# Drive agent keys  
ssh-keygen -t rsa -b 2048 -m PEM -f drive_agent_private.pem -N ""
ssh-keygen -f drive_agent_private.pem -e -m PEM > drive_agent_public.pem
```

These key files are git-ignored for security.
