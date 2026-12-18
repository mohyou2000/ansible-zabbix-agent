# How the pieces fit together

One playbook, one role, and a host that ends up with an agent that talks to a
server.

```
        inventory.ini  ->  site.yml  (hosts: lab, become: true)
                                       |
                                       v
        +--------------------------------------------------------------+
        | role zabbix_agent   defaults/main.yml                        |
        | zabbix_server, hostname, HostMetadata, API                   |
        | credentials, host groups and templates,                      |
        | plugin parameters                                            |
        +--------------------------------------------------------------+
                                       |
                                       v
        +--------------------------------------------------------------+
        | tasks/main.yml, in order                                     |
        | 1  apt: install zabbix-agent2                                |
        | 2  template zabbix_agent2.conf (Server, Hostname,            |
        |    HostMetadata, Include) -> handler restart                 |
        | 3  plugins.yml: 00-ansible-plugins.conf -> restart           |
        | 4  service: started and enabled                              |
        | 5  register_host.yml: host.create through the API            |
        +--------------------------------------------------------------+
                                       |
                                       v
        +--------------------------------------------------------------+
        | the host                                                     |
        | /etc/zabbix/zabbix_agent2.conf                               |
        | /etc/zabbix/zabbix_agent2.d/00-ansible-plugins.conf          |
        | agent 2 running, listening on 10050                          |
        +--------------------------------------------------------------+
                                       |
                                       v
        +--------------------------------------------------------------+
        | Zabbix server                                                |
        | passive checks on 10050, active checks back                  |
        | from the server to the agent                                 |
        +--------------------------------------------------------------+
```

`site.yml` is one play with nothing in it but the `lab` group, `become`, and
the role. Everything that varies per host is a default in
`roles/zabbix_agent/defaults/main.yml`, which is why the inventory only carries
addresses: a host that needs a different server or hostname overrides that
variable in `group_vars` or `host_vars` rather than in the playbook.

The registration task is the only part that talks to the Zabbix API, and it is
tagged `register`, so `--tags register` runs just that and
`zabbix_register_host: false` turns it off for hosts that are registered some
other way. The API password is the one value that must never live in a file
here: it belongs in an encrypted vault, and the default in `defaults/main.yml`
is a placeholder on purpose.

## The checks

```
        tests/, none of which needs a Zabbix server
                                       |
                                       v
        +--------------------------------------------------------------+
        | mock_zabbix_api.py --port 18081                              |
        | answers apiinfo.version, user.login, host.get,               |
        | hostgroup.get, template.get and host.create,                 |
        | and records every call it received                           |
        +--------------------------------------------------------------+
                                       |
                                       v
        +--------------------------------------------------------------+
        | register_host_test.yml                                       |
        | imports tasks/register_host.yml against the mock             |
        | and fails if a call is missing or a rendered                 |
        | parameter is wrong                                           |
        +--------------------------------------------------------------+
                                       |
                                       v
        +--------------------------------------------------------------+
        | verify.yml   (on a real host, after site.yml)                |
        | package present, service running and enabled,                |
        | 10050 reachable, config points at the server,                |
        | agent.ping answers                                           |
        +--------------------------------------------------------------+
```

The two halves answer different questions. `register_host_test.yml` proves the
API tasks send what the server expects, without a server: it runs the real task
file against the mock, and the mock appends every call it receives to
`/tmp/zbx_mock_calls.jsonl`, so the play can assert on what went out. `verify.yml` runs on a
host that has been through `site.yml` and proves the agent is installed,
running, listening and pointed at the right server. The first runs here; the
second needs machines.

## Which file does what

| File | Job |
| --- | --- |
| `site.yml` | the play: group `lab`, become, the role |
| `inventory.ini.example` | the two example hosts and their addresses |
| `roles/zabbix_agent/defaults/main.yml` | every value the role uses, and the plugin map |
| `roles/zabbix_agent/tasks/main.yml` | install, configure, plugins, service, register, in that order |
| `roles/zabbix_agent/tasks/plugins.yml` | the agent 2 plugin settings file |
| `roles/zabbix_agent/tasks/register_host.yml` | log in, skip if the host exists, look up group and template ids, `host.create` |
| `roles/zabbix_agent/templates/zabbix_agent2.conf.j2` | the agent config: Server, ServerActive, Hostname, HostMetadata |
| `roles/zabbix_agent/templates/plugins.conf.j2` | one line per entry in `zabbix_agent2_plugins` |
| `roles/zabbix_agent/handlers/main.yml` | the single restart handler both templates notify |
| `tests/mock_zabbix_api.py` | a stand-in API that records what it was asked |
| `tests/register_host_test.yml` | the registration tasks against that mock |
| `tests/verify.yml` | post-deployment checks on a real host |
