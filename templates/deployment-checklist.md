# Deployment checklist: {{project name}}

Release commit and tag: {{hash, tag}}
Same commit as the test report: {{yes or no}}
Target name: {{name that appears in the command}}
Exact command: `{{command}}`
Hosting account owner: {{client or agency}}
Cost: {{one-time and monthly, price page, date}}

## Before

- [ ] Tests passed on this commit: {{evidence}}
- [ ] Clean build: {{evidence}}
- [ ] Environment variables set by the owner: {{names only}}
- [ ] Backup taken and restore tested: {{evidence or Not applicable}}
- [ ] Client told about timing: {{evidence or Not applicable}}

## After

- [ ] {{health check and expected result}}

## Rollback

Trigger: {{when}}
Steps: {{exact steps}}
Time needed and who decides: {{text}}

## Monitoring

{{what is watched, where alerts go}}

## Result

{{filled in after deployment, or "Not deployed"}}
