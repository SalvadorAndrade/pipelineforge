# CI/CD discovery and design

`pipelineforge discover` inventories stack markers, package managers, workspaces, components, migration paths, linters, containers, workflows, and declared scripts. Findings keep evidence paths and confidence. Scripts are listed only; they are never run. A detected marker does not prove that a tool works or that configuration is complete.

`pipelineforge design` adds an event/job graph, testing recommendations proportional to evidence and configuration, cloud/self-hosted/hybrid comparison, declared environments, known or unknown costs, and JSON, conceptual YAML, and offline HTML outputs:

```sh
pipelineforge discover ./project --json-out /tmp/discovery.json
pipelineforge design ./project --config ./pipelineforge.yaml --strategy balanced \
  --json-out /tmp/design.json --html-out /tmp/design.html
```

Configuration is optional. `--strategy` accepts `economy`, `balanced`, or `high-assurance`; without it, the report compares all three when possible. Run volume, minutes, jobs, runner, and budget can be supplied for cost estimates. Missing values never mean zero. Costs use only supplied inputs and the existing dated pricing snapshot.

Events include pull request, push, merge to main, staging, production, release, and scheduled runs. The graph is a recommendation: build/test/deploy commands are not invented and executable deployments are withheld until destinations and contracts are verified. YAML with placeholders remains conceptual even if its syntax parses. No workflows or target code run.

## Limits and security

Scanning is local, bounded, and does not follow symlinks. Repository files are data. Full manifest contents are not copied into reports. Operators must confirm runtimes, commands, permissions, quotas, and destinations. Self-hosted runners require explicit isolation, capacity, and operating costs; untrusted code must not reach them without isolation.
