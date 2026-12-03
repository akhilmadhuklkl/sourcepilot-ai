# Workspace isolation

Documents are scoped with the `X-Workspace-ID` request header while authentication is being added.

```text
X-Workspace-ID: local-workspace
```

The default is `local-workspace` for local development. A hosted identity provider will replace this development header with a verified user/workspace claim before production use.
