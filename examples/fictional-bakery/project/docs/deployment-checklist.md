# Deployment checklist: Bakery pre-orders

FICTIONAL EXAMPLE. Nothing was deployed.

Release commit and tag: example as shipped
Same commit as the test report: yes
Target name: crumb-bakery-site
Exact command: `netlify deploy --prod --dir public --site crumb-bakery-site`
Hosting account owner: client
Cost: Unknown until the client confirms the hosting plan

## Before

- [ ] Tests passed on this commit: docs/test-report.md
- [ ] Clean build: copy index.html, style.css, order.js and page.js to `public/`, so that docs and tests are not published
- [ ] Environment variables set by the owner: none
- [ ] Backup taken and restore tested: copy of the current site
- [ ] Client told about timing: Pending

## After

- [ ] The page loads over HTTPS, and one test order opens the right email

## Rollback

Trigger: the page does not load, or the email address is wrong
Steps: publish the previous version from the host's deploy list
Time needed and who decides: a few minutes, agency owner

## Monitoring

The client's staff report problems. No monitoring service is included.

## Result

Not deployed
