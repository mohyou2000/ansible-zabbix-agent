# Ansible: Zabbix Agent 2 rollout

> Lab / learning project built on a personal test environment. Not production work and contains no employer data.

Playbook and role that install and configure Zabbix Agent 2 on Debian/Ubuntu hosts and point it at a Zabbix server.

## Checks you can run here

```bash
ansible-playbook --syntax-check site.yml
python3 tests/mock_zabbix_api.py --port 18081 &
ansible-playbook -i localhost, -c local tests/register_host_test.yml
```

Needs `ansible-core` (`pip install ansible-core`) and `python3`. The second command starts a mock Zabbix API; the playbook drives the registration tasks against it and fails if the calls or the rendered parameters are wrong.

`docs/how-it-fits.md` has the one-page map: inventory to play to role to the files that land on the host, plus what the mock API and `verify.yml` each prove.

```bash
cp inventory.ini.example inventory.ini
ansible-playbook -i inventory.ini site.yml --check   # dry run
ansible-playbook -i inventory.ini site.yml
```
Variables are in `roles/zabbix_agent/defaults/main.yml`. The role is idempotent: rerunning it changes nothing if the config already matches.

## Verify a deployment
`ansible-playbook -i inventory.ini tests/verify.yml` checks the agent service, port 10050 and that the config points at your Zabbix server after a rollout.

## Host registration and plugin settings
- `tasks/register_host.yml` registers each host in Zabbix through the JSON-RPC API using only the `uri` module: log in, skip if the host exists, look up host group and template ids by name, then `host.create`. Controlled by `zabbix_register_host`, `zabbix_api_url`, `zabbix_api_user`, `zabbix_api_password` (keep the password in a vault), `zabbix_host_groups`, `zabbix_host_templates`. Run only this part with `--tags register`.
- `tasks/plugins.yml` renders `zabbix_agent2_plugins` (a dict of full plugin parameter names) into `/etc/zabbix/zabbix_agent2.d/00-ansible-plugins.conf`. Run with `--tags plugins`.
- `zabbix_host_metadata` sets `HostMetadata` in the agent config.

Local check of the registration tasks against a mock API: `python3 tests/mock_zabbix_api.py --port 18081 &` then `ansible-playbook tests/register_host_test.yml`. Syntax check: `ansible-playbook --syntax-check site.yml`.

Hand-written, inspired by the zabbix/ansible-collection roles; no code copied.

## Other labs in this series

- [zabbix-monitoring-lab](https://github.com/mohyou2000/zabbix-monitoring-lab) - Compose Zabbix stack, hand-written templates, a Python API toolkit, and NOC checks that run against a saved `/proc` tree.
- [grafana-prometheus-lab](https://github.com/mohyou2000/grafana-prometheus-lab) - Provisioned Grafana with Prometheus and Zabbix datasources, dashboards as JSON, and an alert rule audit that runs on the files.
- [log-pipeline-lab](https://github.com/mohyou2000/log-pipeline-lab) - Fluentd to OpenSearch log pipeline, with the index template and dashboards kept in the repo and checked without OpenSearch.
- [windows-server-virtualization-lab](https://github.com/mohyou2000/windows-server-virtualization-lab) - PowerShell for Hyper-V and PowerCLI inventory, with Python reviews that read the saved exports.

Each one stands alone: its own compose file or playbook, its own checks, nothing shared between them.
