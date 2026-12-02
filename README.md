# Ansible: Zabbix Agent 2 rollout

> Lab / learning project built on a personal test environment. Not production work and contains no employer data.

Playbook and role that install and configure Zabbix Agent 2 on Debian/Ubuntu hosts and point it at a Zabbix server.

```bash
cp inventory.ini.example inventory.ini
ansible-playbook -i inventory.ini site.yml --check   # dry run
ansible-playbook -i inventory.ini site.yml
```
Variables are in `roles/zabbix_agent/defaults/main.yml`. The role is idempotent: rerunning it changes nothing if the config already matches.

## Verify a deployment
`ansible-playbook -i inventory.ini tests/verify.yml` checks the agent service, port 10050 and that the config points at your Zabbix server after a rollout.
