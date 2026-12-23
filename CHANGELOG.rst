=========================================
Ascender Ansible Collection Release Notes
=========================================

.. contents:: Topics

v25.7.3
=======

v25.7.2
=======

Minor Changes
-------------

- ad_hoc_command - the module and the role take ``instance_groups``, the instance groups to run the command on in order of preference.
- credential - documented the ``url`` input (API URL) of the GitHub, GitLab and Bitbucket Data Center token credential types, which names the only server that webhook job statuses are posted to. If you use GitHub Enterprise Server, a self-managed GitLab or Bitbucket Data Center with a version of Ascender that has this field, add ``url`` to the ``inputs`` of your webhook token credentials. Until you do, job statuses are not posted to those servers. ``inputs`` replaces what is stored, so a ``url`` set in the UI but not declared is removed (https://github.com/ctrliq/ascender/pull/1273).
- inventory - the module, the ``inventories`` role and the ``filetree_create`` export take ``allow_jobs_while_syncing``, which lets jobs start against an inventory while it is being synced (https://github.com/ctrliq/ascender/pull/1054).
- job_template, workflow_job_template, instance_group - documented the permissions that Ascender requires to set ``webhook_credential``, ``credential`` and ``pod_spec_override`` (https://github.com/ctrliq/ascender/pull/1273).
- object_diff role - added ``controller_configuration_object_diff_query_params``, extra API query parameters merged into the list each task fetches before diffing. The diff covered a whole organization, so pruning required declaring every object in it; a filter such as ``name__startswith`` narrows it to the objects the declaration is responsible for. Defaults to an empty dict, so behavior is unchanged when unset. The extras can only narrow; the role's own scope parameters always win, and the role fails if the extras use one of them.
- project - the module, the ``projects`` role and the ``filetree_create`` export take ``reuse_requirements``, which reuses downloaded roles and collections across project revisions (https://github.com/ctrliq/ascender/pull/1125).
- workflow_job_template - the module, the ``workflow_job_templates`` role and the ``filetree_create`` export take ``allow_force_node_success_on_relaunch``, which lets a relaunch from failed nodes carry chosen nodes forward as though they had succeeded (https://github.com/ctrliq/ascender/pull/1075).

Bugfixes
--------

- controller_api - accept both the ``Ascender`` product name reported by newer Ascender servers and the ``AWX`` name reported by older ones, so the version check no longer emits "You are using the ascender version of this collection but connecting to Ascender" on every task, and compare only the major versions for both (https://github.com/ctrliq/ascender-collection/issues/345).
- inventories - send a declared empty ``kind``, ``host_filter`` or ``variables`` instead of treating it as undeclared, so a standard inventory (``kind`` of ``''``) can be declared and ``host_filter`` and ``variables`` can be cleared. Omitting the key, or declaring it as ``null``, still leaves the field unchanged (https://github.com/ctrliq/ascender-collection/issues/328).
- job_templates, schedules, workflow_job_templates - send a declared empty ``limit``, ``job_tags`` or ``skip_tags`` instead of dropping it, so ``''`` clears the field. Omitting the key, or declaring it as ``null``, still leaves the field unchanged.

v25.7.1
=======

v25.7.0
=======

Minor Changes
-------------

- Added a ``NOTICE.txt`` naming the upstream projects this collection incorporates code from, ``redhat-cop/infra.aap_configuration``, ``redhat-cop/aap_configuration_extended`` and the ``awx_collection`` directory of ``ansible/awx``, with the licence each is distributed under and a note that the modifications are Ctrl IQ's. The file ships with the built collection alongside ``COPYING``.
- The ``instance_group`` module and the ``instance_groups`` role take ``mesh_node``, the hostname of the hop node that runs a container group's pods on the cluster it lives in (ctrliq/ascender#1058). An empty string takes it off again. ``filetree_create`` exports it.
- The ``job_template`` module and the ``job_templates`` role take ``prevent_relaunch``, which stops anyone relaunching the jobs a template launched (ctrliq/ascender#1067). ``filetree_create`` exports it.
- The ``notification_template`` module accepts ``matrix`` as a ``notification_type`` and documents the configuration keys it takes (ctrliq/ascender#1052).
- The ``organization`` module takes ``notification_templates_changed``, the notifications sent when a job reports changes (ctrliq/ascender#696). The ``job_template`` module already took it, and now the ``job_templates`` and ``organizations`` roles pass it through and ``filetree_create`` exports it for both, so a round trip through a file tree keeps those notifications.
- The ``user`` module and the ``users`` role take a ``preferred_theme``, the id of the UI theme a user is shown, alongside the ``preferred_language`` they already took. The platform has stored a theme per user since the custom theme landed, so until now an account's language could be automated and its theme could not. ``filetree_create`` exports the field as well, so a round trip through a file tree keeps it.
- The ``workflow_job_template`` module and the ``workflow_job_templates`` role take ``allow_overwrite_flow_vars_on_relaunch``, which lets a relaunch from failed nodes be given variables that replace the ones carried over from the original run (ctrliq/ascender#1050). ``filetree_create`` exports it.
- The job_template module takes notification_templates_changed, the notifications sent when a job reports changes, in line with https://github.com/ctrliq/ascender/pull/696
- collect_async_status role - Documented the asynchronous and secure logging variables under the names the role actually reads, ``controller_configuration_async_retries``, ``controller_configuration_async_delay`` and ``controller_configuration_secure_logging``. The README listed the upstream ``aap_configuration_*`` names, which the role has never looked at.
- filetree_create - a schedule's ``dtend`` and ``job_type`` are exported as null instead of an empty string when unset; the schedules role omits both either way.
- filetree_create - an instance ``capacity_adjustment`` is exported as the string the API returns (for example ``'1.00'``), which the instance module accepts for its float option.
- filetree_create role - Documented the connection variables under the names this collection reads, ``controller_hostname``, ``controller_username``, ``controller_oauthtoken`` and ``controller_validate_certs``, in place of the upstream ``aap_*`` names.
- filetree_create, filetree_read roles - Pointed the Requirements section at the ctrliq.ascender collection. Both READMEs linked to the awx.awx and ansible.controller pages under the ctrliq.ascender name.
- filetree_create, object_diff roles - Renamed the internal ``is_aap`` fact to ``is_controller_v4`` and ``aap_version`` to ``controller_version``. Both are set by the roles themselves from the ping endpoint and gate the same API version check as before.
- get_stats playbook - Stopped reading ``awx_license_instance_total`` and ``awx_license_instance_free``, which counted subscription entitlements and are no longer exported, and dropped the settings request that was registered as ``r_subscription`` to print a ``LICENSE`` setting that no longer exists.
- project - The wait on a project update is bounded at 900 seconds when ``timeout`` is not set. ``timeout`` is a field of the project itself, so it cannot carry an argument spec default without writing 900 onto every project the module touches and reporting each one as changed. The bound is applied where the module waits instead, so an unset ``timeout`` leaves the project's own timeout untouched.
- project_update, inventory_source_update - ``timeout`` now defaults to 900 seconds instead of waiting without a limit. Every role dispatches its module under a hardcoded ``async: 1000``, so a wait that never returns was killed by the async wrapper with nothing to read. 900 sits under that ceiling, so the module reports the timeout itself, naming the field it was waiting on and the object's last status. An SCM checkout or an inventory sync is bounded by what it is doing rather than by what the playbook asked it to run, which is why these two take a default and the job and workflow waits deliberately do not: any number there would fail a long job that was going to succeed. Set ``timeout: 0`` to wait without a limit as before.
- roles - Renamed AWX, AAP and Ansible Tower to Ascender across role metadata, documentation and task names. Every role now carries a single ``ascender`` galaxy tag in place of ``aap`` and ``awx``, and the role descriptions and README variable tables name Ascender rather than Ansible Controller. Names the API itself defines are unchanged, among them the ``Red Hat Ansible Automation Platform`` credential type, the ``AWX_ISOLATION_*`` settings and the ``awx_*`` metrics that ``get_stats.yml`` reads.
- workflow_job_template_node - add the only_remove_links option, which takes out the links that are not in the lists given and adds none. The workflow_job_templates role runs it over every node before linking them.

Breaking Changes
----------------

- license module - Removed. It posted a Red Hat subscription manifest to ``/api/v2/config/`` and attached a pool through ``config/attach``. Ascender has no subscription, the platform now answers the POST with an error, and ``config/attach`` has no route at all, so every call the module could make already failed.
- license role - Removed, along with its ``controller_license`` variable and the ``redhat_subscription_username`` and ``redhat_subscription_password`` lookups. It existed only to drive the two modules above.
- subscriptions module - Removed. It read the subscriptions available to a Red Hat or Red Hat Satellite account through ``config/subscriptions``, which the platform no longer serves.
- users role - an entry in ``controller_user_accounts`` that creates a new account without a ``password`` no longer gets ``change_me``; the request reaches the API with no password, and the API decides whether to accept it. Declare ``password`` on new accounts, or set ``controller_user_default_password`` explicitly to keep the previous behavior.
- workflow_job_templates role - a node that is on the controller but not in simplified_workflow_nodes is now removed. It used to stay behind without the link that led to it, which made it a root node that runs as soon as the workflow starts. Set prune_nodes to false on a workflow, or controller_configuration_workflow_job_templates_prune_nodes to false, to keep the old behaviour. An empty simplified_workflow_nodes removes every node; leaving it out keeps them.

Removed Features
----------------

- The ``credential_type`` module no longer offers ``insights`` as a ``kind``. Ascender removed that kind in ctrliq/ascender#932 and refuses it, so it could only fail. The ``credential`` module docs stop listing Insights as a built in credential type, which had been gone for longer.

Security Fixes
--------------

- controller inventory plugin - host and group names, their variables and the ``controller_metadata`` variable are now marked unsafe. With ansible-core 2.16 to 2.18, Jinja in these values was templated on the node running Ansible, and anyone who could edit an inventory, host or group on the controller (or feed one through an inventory source) controls that text. ansible-core 2.19 and later already treat inventory plugin data as untrusted. A variable that holds Jinja on purpose, such as an ``ansible_host`` built from other variables, is now kept as literal text; define it in the playbook or in ``host_vars`` / ``group_vars`` instead.
- filetree_create - directory and file names built from controller object names now go through the new ``ctrliq.ascender.path_component`` filter. An organization named ``..`` wrote its export into the parent of ``output_path``, and the credentials task used the organization name unchanged, so a name such as ``../../x`` created directories outside ``output_path``. The filter also replaces ``$``, because the file modules expand environment variables in paths, so a name such as ``..${HOME}`` would otherwise resolve outside ``output_path``.
- filetree_create - every value the templates export is now written through the new ``ctrliq.ascender.export_yaml`` filter, which double-quotes strings and tags them ``!unsafe``. Before, a resource name, description or variable containing ``{{ }}`` was templated when ``filetree_read`` loaded the export, and one containing a double quote and a newline could add keys to the exported entry.
- flatten_filetree_create_output playbook - write the flattened files through ``export_yaml``, so the ``!unsafe`` tags loaded from the export are kept.
- users role - ``controller_user_default_password`` no longer defaults to the literal ``change_me``, which was sent for every entry in ``controller_user_accounts`` that did not set a password of its own. Because ``ctrliq.ascender.user`` defaults ``update_secrets`` to ``true``, it was also written over the password of accounts that already existed, including token-only accounts meant to have no usable password. The variable is now unset by default, so no password is sent.

Bugfixes
--------

- The instance_group module clears ``credential`` by sending null instead of an empty string. The API returns an unset credential as null, so the empty string never compared equal, every run patched every group given an empty credential, and check mode reported them all as changed. The instance_groups role sends an empty credential to every group when it enforces defaults, so that was every group on every run.
- The instance_groups role passes an empty ``credential`` through to the module instead of dropping it, so a container group can be taken off its credential without turning on enforce defaults.
- The organizations role empties a list when given an empty one, for ``instance_groups``, ``galaxy_credentials`` or any of the ``notification_templates_*`` lists. Each value ended in ``default(..., true)``, which also fires on a falsy value, so ``[]`` turned into ``omit`` and the module was never told to change anything unless ``controller_configuration_organizations_enforce_defaults`` was on. This is the same fix ctrliq/ascender-collection#279 made on the groups, instances, instance_groups and inventories roles, which left organizations out.
- ad_hoc_command_cancel, bulk_job_launch, collect_async_status, hosts, users - correct README variable names and defaults that did not match the role.
- bulk_host_create - document ``controller_configuration_bulk_hosts_async_retries`` and ``controller_configuration_bulk_hosts_async_delay``, which the role reads.
- bulk_host_create role - Corrected the ``short_description`` in the argument spec, which described the role as running a list of ad hoc commands. That text belongs to the ``ad_hoc_command`` role and was copied from it, so the rendered role documentation named the wrong operation entirely.
- credentials, object_diff, project_update, dispatch - correct argument spec defaults that disagreed with ``defaults/main.yml`` (credentials and object_diff secure logging, project_update async retries and delay, the dispatcher's role order); the role defaults are unchanged.
- filetree_create - a name longer than 210 bytes is shortened and given a hash suffix, instead of failing the export with a file name too long for the filesystem.
- filetree_create - a survey password default is exported as an empty string instead of the two characters ``''``, and an inventory ``host_filter`` is exported as the controller returns it.
- filetree_create - booleans and integers are exported as native YAML values instead of quoted strings, and strings keep their type, so ``yes``, ``no`` or ``on`` are no longer turned into booleans and ``1.10`` or ``1.2`` in ``extra_vars`` no longer become floats.
- filetree_create - credentials of an organization whose name contains ``/`` are exported again; the directory was created from the raw name, so writing the file failed.
- filetree_create - multi-line ``extra_vars`` values keep their newlines instead of a literal ``\n``.
- filetree_read - document ``controller_configuration_filetree_read_secure_logging``, the variable the role reads, with its real default of ``true``, in place of ``controller_configuration_filetree_create_secure_logging``, which it never read; also document ``filetree_controller_instances`` (https://github.com/ctrliq/ascender-collection/issues/326).
- filetree_read role - stopped the task name interpolating its own loop variable, which made ansible-core 2.19 and later warn ``Encountered 1 template error. error 1 - '__task_filetree_read' is undefined`` on every run of the role. The banner is rendered once before any loop item exists, so the variable could not resolve there. The per-item detail is kept with ``loop_control.label``, which also shortens it from the whole dictionary to the object name.
- get_stats playbook - read the metrics the platform actually exposes. Every lookup named ``awx_*``, which the platform renamed to ``ascender_*`` along with the package, so each one missed and the playbook reported nothing. The prefix is now taken from the payload, so the playbook works against a release carrying either set of names.
- group, host, inventory, inventory_source, job_template, workflow_job_template - compare ``variables``, ``extra_vars`` and ``source_vars`` structurally against what the API returns; previously a dict was compared with the stored YAML or JSON text, so any object that set one reported a change, and issued a PATCH, on every run.
- group, host, inventory, inventory_source, job_template, workflow_job_template - send ``variables``, ``extra_vars`` and ``source_vars`` as YAML rather than JSON (as JSON when PyYAML is not available), and an empty dict as an empty string, so the stored value reads as YAML in the UI and in exports and ``{}`` clears the field.
- job_templates - document the input list as ``controller_templates``, the variable the role reads, not ``controller_job_templates``.
- multiple roles - document ``controller_configuration_async_retries`` with the fallback of 50 the roles use (60 for project_update), not 30.
- project, project_update, job_launch, job_wait, ad_hoc_command, ad_hoc_command_wait, inventory_source_update, workflow_launch, bulk_job_launch, workflow_node_wait, workflow_approval - A module that gives up on a job before it has finished no longer returns ``started`` and ``finished`` for that job. Ansible's ``async_status`` reads those two names out of every module result to decide whether the async task itself is done, so a ``started`` timestamp beside a null ``finished`` made ``collect_async_status`` keep polling a module that had already exited, for every one of its retries, before ``ignore_errors`` let the real failure message through. Every role that dispatches its module asynchronously was affected, and a failure took the whole retry budget to surface, eleven minutes at 300 retries. Both keys are still returned once the job has finished, which is the only case the modules document.
- users role - Corrected the README description, which read "add/update/remove users to on" and now matches the wording the ``hosts`` and ``notification_templates`` roles already use.
- workflow_job_template - the same fix for links given under related in workflow_nodes. A link type that related leaves out, condition_nodes included, is now treated as having no links.
- workflow_job_template_node - moving a link between two nodes from one type to another, for example from success_nodes to always_nodes, failed with "Relationship not allowed". Every link that has to go is now removed before any new one is added.
- workflow_job_templates role - a node in simplified_workflow_nodes that was left with no links kept the ones it had on the controller, so turning two sequential nodes into parallel ones left the old link in place. Every node is now synced.
- workflow_job_templates role and workflow_job_template - a new version of a graph that turned links around, for example from a to b into b to a, failed with "Cycle detected", because the new link was checked while the old one was still there and left the workflow half linked. Links are now synced in two passes over all the nodes, the first taking out the links that are gone and the second adding the new ones.
- workflow_launch - drop the async retry and delay variables from the argument spec; the role launches synchronously and never read them.

v25.6.2
=======

Minor Changes
-------------

- application - Documented ``client_id`` and ``client_secret`` in ``RETURN``. The module has returned both since it started calling ``create_or_update_if_needed`` with ``auto_exit=False``, but neither appeared in the documentation, so the one chance to capture a confidential application's secret was not discoverable from the module docs.
- bulk_job_launch role - accept ``timeout``.
- dispatch role - Added ``controller_configuration_dispatcher_exclude_roles``, a list of role names the dispatcher skips. Dropping one role previously meant restating the whole ``controller_configuration_dispatcher_roles`` list, or skipping its tag from the command line.
- filetree_create - Export execution and hop instances to ``current_instances.yaml``, under the new ``instances`` tag. Instances were the only resource with a role and a module but no export, so a controller's execution and hop nodes could not round trip through configuration as code.
- filetree_create - export ``job_slice_pinned_hosts`` on job templates, ``webhook_service`` and ``webhook_ref_filter`` on projects, and ``preferred_language`` on users. ``webhook_key`` is a secret the API never returns, so it cannot be exported.
- filetree_create - export ``local_path`` for manual projects. It is left out for SCM projects, where the controller generates the value and exporting it would pin the new project to the old project's directory.
- filetree_create - export a host's ``instance_id``, so it survives an export and import round trip.
- filetree_create - export a node's ``max_retries`` and its conditional links, so a workflow using them survives an export and import round trip.
- filetree_create - export the approval fields ``context_template``, ``required_approvals`` and ``on_timeout``.
- filetree_create - export the instance groups of an inventory source, so they survive an export and import round trip.
- filetree_read - Read ``controller_instances`` from the file tree, under the new ``instances`` tag, so an exported instance list can be fed back to the ``instances`` role.
- host - add ``instance_id`` parameter, the value a remote inventory source uses to uniquely identify the host. The API has always accepted it and ``bulk_host_create`` already exposed it, the ``host`` module did not.
- hosts role - accept ``instance_id`` on each host and pass it to the module.
- inventory - add ``allow_deletes_while_in_use`` parameter, which lets hosts of the inventory be deleted while jobs are running against it. The field was added to the API in Ascender 25.6.1 and defaults to disabled, so deletions keep being rejected until the running jobs finish.
- inventory_source - add ``instance_groups`` parameter, so an inventory source can be pinned to the instance groups it syncs on (added to the API in Ascender 25.5.0). The association is ordered, the same way it is on inventories and job templates.
- inventory_sources role - accept ``instance_groups`` on each source and pass it to the module.
- job_templates role - accept ``job_slice_pinned_hosts`` and ``webhook_key``.
- object_diff role - Corrected the ``var`` on the notification templates entry of ``controller_configuration_object_diff_tasks``. It named ``controller_notification_templates``, which nothing sets, where every other role and the task file itself use ``controller_notifications``.
- projects role - accept ``webhook_service``, ``webhook_ref_filter`` and ``webhook_key``. The role had no webhook support at all.
- roles - Raised the default ``controller_configuration_async_retries`` from 30 to 50 in every role that waits on an async task, so a slow or loaded controller gets longer to answer before the role gives up. ``project_update`` keeps its own default of 60, which was already higher.
- users role - accept ``preferred_language``.
- workflow_job_template - document the approval fields ``context_template``, ``required_approvals`` and ``on_timeout``, which the module already sent to the controller.
- workflow_job_template - handle ``max_retries`` and ``related.condition_nodes`` on the inline ``workflow_nodes``, so node retries and conditional connectors can be described as code instead of only through the ``workflow_job_template_node`` module.
- workflow_job_templates role - Named and labelled the two async waits in the workflow schema. Both were called ``Manage Workflows | Wait for finish the workflow creation`` and neither set a loop label, so a run showed two identically named tasks with no way to tell node creation from link creation, or which node each iteration was waiting on. They now name what they wait on and label each item, matching the other roles.
- workflow_job_templates role - Renamed the role's four tuning variables to follow the convention every other role uses, keyed on the role name - ``controller_configuration_workflow_job_templates_secure_logging``, ``_async_retries``, ``_async_delay`` and ``_loop_delay``. The old names, ``workflow_job_templates_secure_logging``, ``controller_configuration_workflow_async_retries``, ``controller_configuration_workflow_async_delay`` and ``controller_configuration_workflow__loop_delay`` (two underscores), still work - each new default falls back to the old name before its global.
- workflow_job_templates role - accept ``webhook_key``.
- workflow_job_templates role - pass ``max_retries`` and ``condition_nodes`` through to the node module.
- workflow_launch role - accept ``tags`` and ``skip_tags``.

Bugfixes
--------

- configure_controller playbook - Added ``ignore_unknown_extensions: true`` to the ``include_vars`` task. Listing ``extensions: [yml]`` does not filter the directory, it makes ``include_vars`` fail on anything that does not match, so a ``README.md`` or a ``.gitignore`` beside the configuration files aborted the run before any role was called.
- configure_controller playbook - Set ``gather_facts: false``. No role the playbook dispatches reads a gathered fact, so the setup run on localhost was pure startup cost on every invocation.
- controller_api module utils - The timeout message now says how long the wait was, which field it was waiting on and the object's last status, for example ``aborted due to timeout (waited 0.2s for event_processing_finished, last status: running)``, so the next one can be read off the log.
- credential_input_source - Removing a credential input source no longer fails when its target credential is already gone. ``resolve_name_to_id`` failed the task outright, so a teardown that deleted the credential before its input sources could not complete. With ``state=absent`` a missing target credential now exits unchanged; with ``state=present`` it still fails, because an input source cannot be created against a credential that does not exist.
- credentials role - Documented ``credential_type`` as required. The variable table and the argument spec both said no, while the role applies ``| mandatory`` to it and the ``credential`` module declares it ``required=True``, so leaving it out has always failed.
- filetree_create - Exported ``policy_instance_minimum`` and ``policy_instance_percentage`` as numbers. Both were quoted, so they came back as strings where the ``instance_group`` module takes integers, and ``object_diff`` reported a difference where there was none.
- filetree_create - Exported an ``organization`` key for a globally scoped execution environment. The key was omitted when the environment had no organization, and ``controller_object_diff`` requires ``name``, ``organization`` and ``image`` on every item, so comparing an export that contained a global execution environment failed with "Key: 'organization' missing from item in compare_list".
- filetree_create - Exported each setting with its own type instead of quoting everything. An integer came out as ``"1800"``, a boolean as ``"false"`` and a null as the string ``"null"``, which the ``settings`` module cannot turn back into null.
- filetree_create - Exported the hosts and groups of an inventory that also has an inventory source. Both queries returned an empty list for any such inventory, so hosts and groups created by hand were missing from the export while the inventory itself was written out. The queries already exclude source-created objects with ``not__description=imported``, and ``current_hosts.j2`` still skips a host whose own ``has_inventory_sources`` is set, so only the static objects are exported.
- filetree_create - Read the instance group credential name from ``summary_fields`` rather than fetching it, which drops one API call per instance group that has a credential.
- filetree_create - Removed the loop variable from the organizations output-directory task name. The name referenced the task's own ``loop_var``, which is not in scope while the name is templated, so a run with ``flatten_output`` enabled skipped the block but still reported "Encountered 2 template errors" and printed a garbled task name.
- filetree_create - Stopped emitting an ``instances`` key for an instance group that has none, where it wrote a null value, and an empty export now renders ``controller_instance_groups`` as ``[]`` rather than null, which is what the instances export already does.
- filetree_create - Stopped passing non-string values to ``from_yaml`` in the export templates. The API returns ``variables``, ``source_vars``, ``extra_data`` and ``extra_vars`` as a dict or a list as often as a string, and ``from_yaml`` on those emits "The from_yaml filter ignored non-string input", deprecated and removed in ansible-core 2.23. All ten call sites, across the group, host, inventory, inventory source, schedule, job template and workflow job template templates, now convert only when the value is a string.
- filetree_create - Stopped rewriting setting values that merely contain ``True``, ``False`` or ``None`` as a substring. A blind ``replace()`` meant ``https://None.example.com/True/path`` was exported as ``https://null.example.com/true/path``.
- filetree_create - export a group's ``children``. Without them the export flattened a nested inventory, every group came back but the hierarchy between them was gone.
- filetree_create - export approval nodes as ``approval_node`` again. The block was nested inside the ``job_type`` guard, and approval nodes carry no job type, so it never ran. It also matched the node type against ``approval`` while the API reports ``workflow_approval``, and the match is anchored, so even reachable it would not have fired. Approval nodes came out of the export as if they pointed at a unified job template and lost their approval settings, which meant a workflow with an approval could not be rebuilt from its own export.
- filetree_create - export the fields the templates were dropping, so a controller can be rebuilt from its own export. Inventory sources lost ``host_filter``, ``execution_environment``, ``verbosity``, ``timeout``, ``overwrite_vars``, ``update_cache_timeout``, ``scm_branch``, ``enabled_var`` and ``enabled_value``; instance groups lost ``is_container_group``, ``credential``, ``pod_spec_override``, ``max_forks``, ``max_concurrent_jobs`` and ``policy_instance_list``, so a container group came back as a plain one; organizations lost ``max_hosts``, ``default_environment``, ``instance_groups`` and ``galaxy_credentials``; workflows lost ``job_tags``, ``skip_tags``, ``webhook_credential`` and four ``ask_*_on_launch`` flags; projects lost ``scm_track_submodules`` and ``signature_validation_credential``; job templates lost ``instance_groups``; a disabled host came back enabled; and a notification template lost its description.
- filetree_create - leave ``simplified_workflow_nodes`` out of a workflow that has no nodes, instead of writing the key with nothing under it. That is where the null the role choked on came from, so a workflow created as a placeholder could not be re-applied from its own export.
- groups role - associate children in a second pass, once every group in the list exists. The role handles the list asynchronously, so a group naming a child that the same run had not created yet failed with ``Could not find groups with name <child>``, which is exactly the shape the export produces when a parent is listed before its child.
- groups, instance_groups, instances, inventories roles - Preserved explicitly empty membership lists. ``hosts``, ``instances``, ``policy_instance_list``, ``peers``, ``instance_groups`` and ``input_inventories`` were converted to ``omit`` by a ``default(..., true)`` that treats an empty list as unset, so there was no way to empty one from role data. An empty list now clears; omitting the key still leaves the membership unchanged.
- inventories role - Documented ``constructed`` as a valid inventory ``kind``. The table listed only ``''`` and ``smart`` while the ``inventory`` module has always accepted ``constructed``, and the same table already documented ``input_inventories`` as the input for a constructed inventory.
- inventory_source - Accepted ``ascender`` as a source and stopped offering three the platform rejects. Ascender renamed the ``controller`` inventory source to ``ascender``, so using an Ascender controller as an inventory source was impossible through this collection: ``source=ascender`` was refused by the argument spec and ``source=controller`` was refused by the API. ``rhv`` and ``insights`` are no longer offered either, both having been removed from the platform's source choices.
- inventory_source - Removing an inventory source no longer fails when its inventory is already gone. ``state=absent`` now exits unchanged instead of failing with "The specified inventory was not found".
- inventory_sources, inventory_source_update roles - Updated the documented source choices to match.
- inventory_sources, projects roles - Preserved explicitly empty association lists. The ``notification_templates_*`` lists, and ``instance_groups`` on ``inventory_sources``, were converted to ``omit`` by a ``default(..., true)`` that treats an empty list as unset, so there was no way to clear an existing association from role data. An empty list now clears; omitting the key still leaves the association unchanged.
- job_templates, workflow_job_templates, schedules roles - Preserved an explicitly empty ``extra_vars`` or ``extra_data``. Both were converted to ``omit`` by a ``default(..., true)`` that treats an empty dict as unset, so there was no way to clear them from role data. ``{}`` now clears; omitting the key still leaves the existing value unchanged.
- job_templates, workflow_job_templates, schedules roles - Preserved explicitly empty association lists. ``labels: []``, ``credentials: []``, ``instance_groups: []`` and the ``notification_templates_*`` lists were converted to ``omit`` by a ``default(..., true)`` that treats an empty list as unset, so there was no way to clear an existing association from role data. An empty list now clears; omitting the key still leaves the association unchanged.
- license role - Added ``use_lookup`` to the condition that routes to the subscription tasks. Setting ``controller_license.use_lookup`` on its own matched neither of the two existing clauses, so the role ran no task and reported success without installing anything.
- object_diff role - Fixed the smart inventory exclusion. ``not__kind`` was given twice in the same query parameter dictionary, so only the second value, ``constructed``, ever applied and smart inventories were compared as though they held their own hosts.
- object_diff role - Stopped listing source-imported hosts and groups for removal, and stopped skipping the static ones. The inventory query excluded every inventory that had an inventory source, so hand created hosts and groups in a mixed inventory were never compared, while the per-object query pulled in imported ones. It now keeps those inventories and rejects imported objects individually.
- project - Stopped offering ``insights`` as an ``scm_type``. Ascender comments it out of the project model's ``SCM_TYPE_CHOICES``, so the value passed the module's argument spec and was then refused by the API. The remaining choices are ``manual``, ``git``, ``svn`` and ``archive``.
- project, project_update, job_launch, job_wait, ad_hoc_command, ad_hoc_command_wait, inventory_source_update, workflow_launch, bulk_job_launch, workflow_node_wait, workflow_approval - A ``timeout`` of 0 waits without a limit again, as the ``project`` module documents and as the collection did before 25.5.0, instead of aborting on the first poll. The ``projects`` role sends a literal 0 whenever a project sets ``timeout`` or ``job_timeout`` or ``controller_configuration_projects_enforce_defaults`` is on, so every such project failed with "aborted due to timeout" a fraction of a second into an update that then succeeded on the controller. This supersedes the 25.5.0 entry "honor an explicit ``timeout=0`` by aborting immediately instead of waiting forever": a wait whose budget is zero aborts before its first poll can return, so it could never succeed. Leaving ``timeout`` unset and setting it to 0 both mean no limit, and a positive value is unaffected.
- projects role - Updated the documented ``scm_type`` choices to match.
- schedule - Corrected the examples that build an ``rrule`` from the lookup plugins. They passed the result of ``query()``, which is a list, to a parameter that takes a string, and the rruleset example used ``every`` and ``on_days``, which are not parameters of ``schedule_rruleset``. The rules take ``interval`` and ``byweekday``, and both lookups now end in ``| first``.
- workflow_job_template_node - Removing a workflow node no longer fails when its workflow job template is already gone. ``state=absent`` now exits unchanged instead of failing with "The workflow was not found on the controller instance server".
- workflow_job_templates role - Collected async failures under one key. The workflow itself and its node links filed errors under ``controller_workflow_errors`` while its nodes used ``controller_workflows_errors``, so a caller reading ``controller_configuration_role_errors.controller_workflows_errors`` saw the node failures and missed the other two. Every failure from the role now lands under ``controller_workflows_errors``.
- workflow_job_templates role - stop failing on a workflow with no nodes. A workflow whose node list is absent, empty or null is a workflow with no graph yet, not an error, and the role died on it with ``The `loop` value must resolve to a 'list', not 'NoneType'``.

v25.6.1
=======

Minor Changes
-------------

- No changes - New version to match Ascender

v25.6.0
=======

Minor Changes
-------------

- job_list - Documented the ``all_pages`` default as ``false`` instead of the string ``'no'``, so the rendered documentation matches the argument spec.
- object_diff role - Simplified the check for the installed module collection. The rescue branch ran the same ``ctrliq.ascender`` lookup as the block it was recovering from, and both arms of the resulting expression produced the same plugin name, so it could never change the outcome.
- workflow_job_template_node - Aligned the status check on the ``condition_nodes`` re-association with the one on a new association. Re-associating an edge whose condition parameters changed set ``changed`` only on a 204, and let a 200 or a 201 through without it. The disassociate that runs first returns 204 and sets the flag, so no run reported the wrong result, but the two paths now accept the same statuses.

Breaking Changes
----------------

- export, import, controller_export_diff - These modules now require `ascender-kit <https://pypi.org/project/ascender-kit/>`_ (importable as ``ascenderkit``) instead of ``awxkit``. The client moved out of the Ascender repository into `its own project <https://github.com/ctrliq/ascender-kit>`_, where it was renamed; the ``awxkit`` distribution on PyPI is the separate AWX client and is no longer used. Install the new one with ``pip install ascender-kit``; it needs Python 3.11 or newer on the controller node.
- module_utils - Renamed the shared client base class ``ControllerAWXKitModule`` to ``ControllerAscenderKitModule`` and moved it from ``module_utils/awxkit.py`` to ``module_utils/ascenderkit.py``, following the rename of the underlying library.

Bugfixes
--------

- ad_hoc_command, job_launch, schedules and workflow_job_templates roles - Fixed integer fields set to ``0`` being silently dropped. ``forks``, ``verbosity``, ``job_slice_count``, ``job_timeout`` and the schedule and workflow node ``timeout`` were passed through ``default(omit, true)``, whose boolean form treats ``0`` as unset, so those values never reached the module.
- applications role - Documented ``redirect_uris`` as a ``list`` instead of a space separated ``str``. The ``application`` module takes ``type: list`` with ``elements: str`` and joins the entries itself, so following the role README produced a type error at runtime.
- applications role - Fixed ``skip_authorization: false`` being silently dropped. The value was passed through ``default(..., true)``, whose boolean form treats ``false`` as unset, so the flag could only ever be turned on.
- applications role - Fixed an application's redirect URIs being cleared when the item did not list ``redirect_uris``. The role sent an empty list, which the module turns into an empty string. It is now omitted unless ``controller_configuration_applications_enforce_defaults`` is set, matching how the other optional fields in the role behave. An explicitly provided empty list is still sent, so the URIs can be cleared on purpose.
- collect_async_status role - Fixed a failed item being reported as ``Unknown Error`` when the API returned its reason under ``detail`` or ``error`` rather than ``msg``. Both keys are now read before falling back, so the controller's own explanation reaches the output.
- controller_api module utils - ``create_if_needed`` and ``update_if_needed`` returned ``None`` when an ``on_create`` or ``on_update`` callback was given and the callback handed control back instead of exiting the module itself. Callers combining a callback with ``auto_exit=false`` lost the created or updated item, so the item is now returned on that path too, the same as the plain ``auto_exit=false`` path.
- controller_object_diff lookup - Fixed the role comparison passing the ignored key as a bare string, which made the filter match on substrings of ``state`` rather than on the key itself.
- credential_types role - Fixed a Jinja block tag in ``injectors`` reaching the controller with its escaping still in place. The role turns the ``{  {`` an author writes back into ``{{`` so the expression survives templating, but ``{  %`` had no such rule, so a credential type using ``{% if %}`` or ``{% for %}`` in an injector was created with the literal spaced form.
- dispatch role - Moved ``instance_groups`` after ``credential_types``, ``credentials`` and ``credential_input_sources`` in ``controller_configuration_dispatcher_roles``. A container group names the credential holding its Kubernetes or OpenShift connection, and the credential did not exist yet when the instance groups ran, so a full configuration run failed on the first pass and only worked on a second.
- inventories, hosts, groups, inventory_sources, credential_types and notification_templates roles - Fixed an item that leaves ``variables``, ``source_vars``, ``injectors`` or ``messages`` unset failing with ``argument ... is of type str and we were unable to convert to dict`` on ansible-core 2.19 and later. The value was piped through ``regex_replace`` after ``default(..., true)``, and that string filter turned the fallback into text, so the module received the literal omit placeholder instead of the argument being dropped. The filters now run only when the item actually provides a value.
- inventory_source_update role - Fixed the inverted ``changed_when`` on the async task that starts the update. The condition reported changed exactly when the task had not changed anything, so a run that updated nothing came back changed and a run that started an update came back ok. The async task now reports changed only in check mode, where the result is the real one, matching the other roles.
- inventory_sources, job_templates, organizations, projects, schedules and workflow_job_templates roles - Fixed ``labels`` and the ``notification_templates_*`` lists being dropped when an item sets them directly. The expressions read the API export form, ``related.labels`` and ``related.notification_templates_*``, before the key on the item itself, and an item that carries the direct key alone came out as ``omit``, so the labels and notification templates were never applied. The item's own key is now read first and the ``related`` form is the fallback, which keeps exported data working.
- schedule - Fixed a ``TypeError`` on ``NoneType`` when ``unified_job_template`` names an object that cannot be resolved. ``allow_none=False`` does not cover the case where the lookup is additionally scoped by ``search_fields`` and matches nothing, so the module indexed ``None`` and crashed with a traceback that named neither the schedule nor the template. The lookup is now guarded the same way ``execution_environment`` already is, failing with the name it could not find.
- schedules role - Fixed a schedule with no ``execution_environment`` failing when ``controller_configuration_schedules_enforce_defaults`` is set. The role sent an empty string, which the API rejects, rather than leaving the argument out. It now falls back to ``omit`` whether or not defaults are enforced.
- workflow_job_template - Fixed an entry in ``workflow_nodes`` without an ``identifier`` failing with a bare ``KeyError`` traceback part way through the run, after some nodes had already been created. The suboption is documented as required but ``workflow_nodes`` has no suboptions in the argument spec, so nothing enforced it. The module now fails up front with a message naming the offending entry.
- workflow_job_template_node - Fixed ``condition_nodes`` always reporting changed and rewriting every conditional link on each run. The existing conditions were read from the ``condition_nodes`` sub-endpoint, which lists the target nodes without any of the per-edge condition data, so every link always compared as different. The module now reads the node's ``condition_edges`` data instead, and encodes ``expected_value`` the way the API stores it.
- workflow_job_template_node - Fixed the disassociate on a changed ``condition_nodes`` edge passing an error through in silence. The response was read only to set ``changed`` on a 204, so a 4xx or a 5xx fell straight into the re-associate that follows, hiding the failure and leaving the edge in whatever state the controller had left it. It now fails with the returned detail, the way the disassociate of a removed edge already did.
- workflow_job_template_node - Restricted the ``condition_nodes`` ``operator`` choices to ``eq`` and ``ne``. The other choices (``lt``, ``gt``, ``le``, ``ge``, ``in`` and ``not_in``) passed argument validation but were always rejected by the controller, which only evaluates equality for conditional links.
- workflow_job_templates role - Fixed ``state: absent`` on a workflow that also defines its nodes failing the run. The schema tasks went on creating the nodes after the workflow they belong to had been deleted. The node loop now runs only when the workflow's own state is present.

v25.5.1
=======

Bugfixes
--------

- Resolve unit test to align with changes in Ascender Notifications with blank bodies

v25.5.0
=======

Release Summary
---------------

First release of the collection under the ``ctrliq.ascender`` namespace, modernized for current ansible-core and brought up to Ansible Galaxy standards.

Minor Changes
-------------

- Added RETURN documentation to every module that was missing it, so the full module reference now documents its return values.
- Updated the inventory and lookup plugins to import from ``ansible.module_utils.common.text.converters`` and the Python 3 standard library instead of the deprecated ``_text`` and ``six`` modules.
- application - return the OAuth2 ``client_id`` and ``client_secret`` in the module result so the secret (shown only once, at creation) can be captured.
- controller inventory plugin - support the standard Ansible inventory caching options (``cache``, ``cache_plugin``, ``cache_timeout``, ``cache_connection``, ``cache_prefix``). Previously the plugin accepted the ``cache`` argument but never used it, so every run refetched the inventory from the API.
- controller_api module utils - catch ``json.JSONDecodeError`` directly instead of the broader ``ValueError``, dropping a stale "only available on Python 3.5+" comment.
- controller_api module utils - match the ``controller_host`` scheme check case-insensitively with a raw string regex, so a host given as ``HTTPS://...`` is not double-prefixed into ``https://HTTPS://...``.
- controller_api module utils - remove the broken ``packaging.version.Version`` fallback for parsing versions; ansible-core 2.16+ always provides ``ansible.module_utils.compat.version.LooseVersion``, and the fallback would have crashed on first use since ``Version`` lacks the ``.version`` attribute used at the call site.
- controller_api module utils - use the ``boolean`` helper directly instead of aliasing it to the removed-in-Python-3.12 ``strtobool`` name.
- inventory_source - accept ``terraform`` as a ``source``, matching the Terraform state inventory plugin supported by the controller.
- job_template - add ``job_slice_pinned_hosts`` parameter, a comma separated list of host names to include in every slice of a sliced job.
- job_template - add ``webhook_key`` parameter to set the shared secret that the webhook service uses to sign requests. The API treats this field as write-only, so supplying it always reports a change; omit it to leave the server value untouched.
- job_template, workflow_job_template - accept ``bitbucket_dc`` as a ``webhook_service``, which the controller has supported since migration 0188.
- project - add ``webhook_service``, ``webhook_ref_filter``, and ``webhook_key`` parameters to configure webhook-triggered syncs, matching the fields already supported on ``job_template``.
- schedule_rrule and schedule_rruleset lookup plugins - validate timezone names with the standard library ``zoneinfo`` module instead of ``pytz``, removing the third-party ``pytz`` requirement.
- user - added the ``preferred_language`` option, matching the per-user UI language field exposed by the controller API.
- workflow_job_template - add the ``webhook_key`` parameter to set the shared secret the webhook service uses to sign requests, matching the existing ``webhook_service``/``webhook_credential`` support.
- workflow_job_template_node - Add ``condition_nodes`` parameter for conditional workflow connectors that route execution based on upstream ``set_stats`` artifacts (https://github.com/ctrliq/ascender-collection/pull/208).
- workflow_job_template_node - Add ``context_template`` suboption to the ``approval_node`` parameter for rendering dynamic context messages from upstream artifacts (https://github.com/ctrliq/ascender-collection/pull/206).
- workflow_job_template_node - Add ``required_approvals`` and ``on_timeout`` suboptions to the ``approval_node`` parameter for multi-approver quorum support (https://github.com/ctrliq/ascender-collection/pull/207).
- workflow_job_template_node - add the ``max_retries`` parameter to control how many times a node's job is automatically retried after failing before its failure paths are followed.
- workflow_launch - add ``tags`` and ``skip_tags`` parameters that drive the ``job_tags``/``skip_tags`` prompts on a workflow job template launched with ``ask_tags_on_launch``/``ask_skip_tags_on_launch``.

Breaking Changes
----------------

- Raised the minimum required ansible-core to 2.16. The modules and plugins are now Python 3 only; the legacy ``six`` based Python 2 compatibility shims have been removed.
- Removed the long-deprecated ``tower_*`` module and plugin redirects (their announced removal date was 2022-01-23). Use the current ``ctrliq.ascender.*`` names instead.
- Renamed the collection from ``awx.awx`` to ``ctrliq.ascender``. Playbooks must update their fully-qualified module, plugin and doc-fragment names (for example ``awx.awx.job_launch`` becomes ``ctrliq.ascender.job_launch``). The collection now lives in its own repository at https://github.com/ctrliq/ascender-collection.
- ad_hoc_command - Remove ``extra_vars`` parameter that is no longer supported by the Ascender API (https://github.com/ctrliq/ascender-collection/pull/213).

Removed Features
----------------

- job_template - removed the deprecated ``credential`` and ``vault_credential`` parameters, use the ``credentials`` list parameter instead.
- job_template - removed the legacy ``force_handlers_enabled``, ``fact_caching_enabled``, ``diff_mode_enabled`` and ``concurrent_jobs_enabled`` aliases, use the ``force_handlers``, ``use_fact_cache``, ``diff_mode`` and ``allow_simultaneous`` parameters instead.
- role - removed the deprecated singular ``user``, ``team``, ``target_team``, ``inventory``, ``job_template``, ``workflow``, ``credential``, ``organization`` and ``project`` parameters, use the plural equivalents (``users``, ``teams``, ``target_teams``, ``inventories``, ``job_templates``, ``workflows``, ``credentials``, ``organizations``, ``projects``) instead.

Bugfixes
--------

- ad_hoc_command_cancel - document that ``changed`` is returned on success; the previous ``id`` entry did not match what the module actually exits with.
- ad_hoc_command_wait, ad_hoc_command_cancel - fix the ``interval`` descriptions ("in sections" typo and a sentence truncated mid-word).
- application - apply the ``skip_authorization`` parameter, which was documented and in the argument spec but never read or sent to the API.
- auth doc fragment - document that ``request_timeout`` is not honored by the export and import modules, which connect through awxkit without a timeout. The caveat previously lived in the plugin doc fragment, where it was wrong (lookup and inventory plugins do honor ``request_timeout``), and has been removed from there.
- auth doc fragment - the ``validate_certs`` description lead sentence was inverted ("Whether to allow insecure connections"); it now correctly describes SSL certificate validation.
- auth documentation fragment - document the ``CONTROLLER_REQUEST_TIMEOUT`` environment variable fallback for ``request_timeout`` and refer to the real ``controller_config_file`` parameter name in the notes.
- auth_plugin doc fragment - the notes no longer reference a ``config_file`` option that no plugin exposes; config files in the standard locations are still read.
- awxkit module utils - catch errors from ``connection.logout()`` and downgrade them to a warning instead of letting them raise, so a connection problem during the original failure does not mask the real error with a raw traceback (previously ``fail_json`` calling ``logout()`` on a dropped connection could crash the module instead of reporting the original failure).
- build - update the stale ``build_ignore`` entry for the images directory to ``docs/images``, matching where the directory was moved; previously the entry matched nothing and ``docs/images/completeness_test_output.png`` (an asset only referenced by the already-excluded ``docs/TESTING.md``) shipped in the built collection artifact.
- bulk_host_create - declare the documented suboptions of ``hosts`` in the argument spec so that missing required fields and misspelled suboptions fail with a clear module validation error instead of an opaque API 400.
- bulk_host_create role - default ``controller_bulk_hosts`` to an empty list so including the role without the variable no-ops instead of failing with an undefined variable error.
- bulk_job_launch - correct the documented default of ``job_slice_count``; it was documented as the string ``'1'`` for an integer field, but the API applies no default and falls back to the job template's own job slice count.
- bulk_job_launch - declare the documented suboptions of ``jobs`` in the argument spec so that a missing ``unified_job_template``, invalid ``job_type``/``verbosity`` choices, and misspelled suboptions fail with a clear module validation error instead of an opaque API 400.
- bulk_job_launch - remove the nonexistent top-level ``credentials`` parameter from the documented example, which failed with "Unsupported parameters" when copy-pasted.
- bulk_job_launch role - do not fail on items without the optional ``name`` key; the loop label dereferenced it unguarded.
- bulk_job_launch role - read the documented ``job_tags`` item key; previously the role read ``tags``, so the user's tag restriction was silently dropped and all jobs ran untagged.
- collect_async_status role - honor the collection-wide ``controller_configuration_*`` variables instead of ``aap_configuration_*`` names that nothing in this collection sets.
- controller inventory plugin - release the write-scope OAuth token created for username/password auth once the inventory refresh completes; previously the plugin never logged out, leaking one token per refresh.
- controller_api - map the ``ascender`` collection type to the ``AWX`` product name the server reports, so the version check no longer emits "You are using the ascender version of this collection but connecting to AWX" on every task and again compares the collection and controller major versions.
- controller_api lookup - make ``expect_one`` compare and report the API ``count`` of matching objects instead of the length of the first page of results, which silently passed or reported the page size (for example 25) on paginated endpoints.
- controller_api lookup - raise a clear error when ``expect_one`` is set and a list view response has no ``count`` field, instead of failing with a raw ``KeyError``.
- controller_api lookup - release the write-scope OAuth token created for username/password auth once the query completes; previously the lookup never logged out, leaking one token per call.
- controller_api lookup - stop passing ``{}`` as the ``hostvars`` positional argument of ``get_option('query_params')``; the second positional parameter is not a default value.
- controller_api module utils - coerce ``request_timeout`` read from an INI config file to a number; previously every request failed with a ``TypeError`` when the setting came from an INI file.
- controller_api module utils - fall through to the normal name search when a named URL lookup for a name containing ``++`` returns 404, instead of failing the module (this made ``state=present`` unable to create such objects and ``state=absent`` non-idempotent).
- controller_api module utils - guard the ``X-API-Product-Version`` comparison against a single-component version header (for example ``4``), which previously raised an uncaught ``IndexError`` and failed the module for what should at most be a version-mismatch warning.
- controller_api module utils - pass a null ``timeout`` through ``wait_on_workflow_node_url`` correctly instead of raising a ``TypeError`` when computing the revised timeout after the workflow node is found.
- controller_api module utils - show the real error message when ``controller_config_file`` cannot be loaded, instead of crashing with ``TypeError - Value of unknown type`` while formatting the failure.
- controller_api module utils - stop including the raw login response body in the failure message when the ``/api/v2/tokens/`` response cannot be parsed; a token minted by the server before the parse failure was being leaked into module failure output with no way to look up and delete it afterwards.
- controller_export_diff - compare organizations safely when either side is ``None`` (e.g. a user-owned credential) or given as a plain string instead of a dict; previously this crashed with ``AttributeError``.
- controller_export_diff - fix a ``NameError`` in the failure handler that could mask the real error when the exception happened before any compare item had been processed for a resource.
- controller_export_diff - stop including controller-only leftovers in the output when ``set_absent=False`` and ``with_present=True``; they were spliced in with no ``state`` key at all, which defeated ``set_absent=False`` for anything applying the returned states. The output in that combination is now just the compare items, all marked ``present``.
- controller_object_diff lookup - Fix ``KeyError`` crash when comparing resources that have no organization, such as default execution environments and the built-in Ansible Galaxy credential (https://github.com/ctrliq/ascender-collection/pull/212).
- credential - allow a credential's description to be cleared by passing an empty string (previously an empty description was silently dropped).
- credential - resolve user-owned credentials when ``user`` is set by clearing the organization from the lookup, so they can be found and removed.
- credential - send an explicitly empty ``inputs`` dict to the API so stored inputs can be wiped; previously ``inputs={}`` was silently dropped.
- credential_input_source - allow ``metadata`` and ``description`` to be cleared by passing empty values; previously they were silently dropped.
- credential_type - allow ``description``, ``inputs``, and ``injectors`` to be cleared by passing empty values; previously they were silently dropped and the old values kept.
- credentials role - default secure logging to false as documented in the README and as every sibling role does (it silently defaulted to true).
- credentials, teams roles - fix stale and misspelled loop variable references in the async status labels.
- execution_environment - Fix inability to clear ``credential`` by passing an empty string (https://github.com/ctrliq/ascender-collection/pull/209).
- execution_environment - allow the description to be cleared by passing an empty string (previously an empty description was silently dropped).
- execution_environment - do not default ``pull`` to ``missing`` and only send it when explicitly specified; previously any playbook that merely ensured an execution environment existed silently overwrote a blank (server-default) pull policy with ``missing`` and reported changed. Add ``''`` to the allowed choices so a blank pull policy can be restored explicitly.
- execution_environment - do not send ``image`` when it was not specified; previously updating any other attribute of an existing execution environment without re-passing ``image`` always failed with an API validation error.
- execution_environments role - honor the documented ``execution_environments`` alias; previously the task was skipped unless ``controller_execution_environments`` was defined, so alias usage silently created nothing. A default empty list is added, matching the sibling roles.
- export - document that ``assets`` is always returned on success; the previous condition referenced a file-writing option that does not exist.
- export, controller_export_diff - allow these read-only modules to run under ``--check`` instead of failing; the shared awxkit module utils forced ``supports_check_mode=False`` on every module regardless of what it declared. ``import`` still declines check mode since it writes to the controller.
- get_stats playbook - correctly accumulate the logged-in user list (previously the accumulator was reset every iteration, so at most one user was counted), compare last login against today instead of an always-true inverted subtraction, and honor ``CONTROLLER_VERIFY_SSL`` instead of hardcoding ``validate_certs=false``.
- group - allow all hosts or children to be removed by passing an empty list; previously ``hosts=[]`` and ``children=[]`` were silently ignored and the existing members were left in place.
- host - Fixed ``enabled`` being unconditionally sent in the API payload, which could reset a host's enabled state when the parameter was not specified.
- hosts, instances roles - honor an explicit ``enabled=false`` and ``managed_by_policy=false``; the boolean-true form of ``default()`` treated an explicit false as unset, dropping or inverting the value.
- import - capture errors logged by both the ``awxkit.api.pages.api`` and ``awxkit.api.pages.page`` loggers during import_assets, matching the export module; previously errors logged only by the page logger were swallowed and the module could report success despite import failures.
- import - honor the module's declared lack of check mode support; previously ``--check`` was accepted and the import was actually performed against the controller.
- instance - coerce numeric peer values to integers so repeat runs are idempotent; previously string IDs never matched the API response and every run issued a needless update, with check mode always reporting a change.
- instance - fix the "Remove peers" example to use ``peers=[]``; the documented bare ``peers`` value is null and is (correctly) ignored, making the example a no-op.
- instance_group, schedule, inventory_source, organization, project, job_template, workflow_job_template_node - Fixed nullable foreign key fields not being clearable by passing an empty string, matching the pattern already used by other modules.
- inventory - do not send ``kind`` and ``host_filter`` when they were not specified; previously updating any attribute of a smart or constructed inventory without re-passing ``kind`` silently converted it to a regular inventory, and every run issued a needless PATCH that made check mode always report a change.
- inventory - fail with a clear error when ``input_inventories`` is provided but the inventory is not, and will not become, ``kind=constructed``; previously the option was silently discarded with no error and no effect.
- inventory - honor ``input_inventories`` when updating an existing constructed inventory without re-passing ``kind=constructed`` in the same task.
- inventory - preserve the order of ``input_inventories`` on a constructed inventory by treating them as an ordered association.
- inventory_source - Fix error messages when inventory or source project is not found to display the resource name instead of an internal filter dictionary (https://github.com/ctrliq/ascender-collection/pull/210).
- inventory_source - do not rename the inventory source to its numeric ID when it is looked up by ID and ``new_name`` is not given.
- inventory_source - fail with the intended error message instead of a ``KeyError`` traceback when creating a new inventory source without the ``source`` parameter.
- inventory_source_update - Fix error message when inventory is not found to display the resource name instead of an internal filter dictionary (https://github.com/ctrliq/ascender-collection/pull/210).
- inventory_source_update - report the inventory source name instead of dumping the whole inventory JSON object into failure and timeout messages while waiting for the update.
- inventory_source_update role - fix a misspelled register reference in the check mode error flag, which could never fire, so failing source updates were silently missed in check mode.
- inventory_source_update role - honor the documented ``inventory_sources`` alias; previously the task was skipped unless ``controller_inventory_sources`` was defined, so alias usage silently launched nothing.
- job_cancel - the RETURN documentation no longer describes an ``id`` value that the module never returns.
- job_cancel, ad_hoc_command_cancel - no longer fail with a generic HTTP 405 error when the job or command finishes between the ``can_cancel`` check and the cancel request; the race is now treated the same as a job that is not running, so ``fail_if_not_running=false`` tolerates it and ``fail_if_not_running=true`` fails with the intended message.
- job_launch - validate ``execution_environment``, ``forks``, ``instance_groups``, ``job_slice_count``, ``labels``, and ``job_timeout`` against the job template's corresponding prompt-on-launch flags; previously these fields were posted to the API unchecked, so the API silently dropped them when the template did not allow prompting for them, and the module reported success instead of failing like it already does for ``limit`` and ``tags``.
- job_launch - validate falsy prompt values such as ``verbosity=0`` and ``diff_mode=false`` against the job template's prompt-on-launch flags; previously they bypassed the check and were silently ignored by the API, so the job launched with the template's value instead of failing.
- job_launch, groups, inventory_source_update, notification_templates, workflow_job_templates roles - correct the async retry/delay and secure logging variable names in ``meta/argument_specs.yml`` (and the README tables that repeated them) to match the variables the tasks actually read; the specs advertised names such as ``controller_configuration_groups_secure_logging`` or ``controller_configuration_notification_templates_async_retries`` that the roles never consumed, so anyone setting the documented variable was silently ignored.
- job_list - document ``next`` and ``previous`` as page URL strings as returned by the API, not integers.
- job_list - fail with the API error details when the controller rejects the query (for example an invalid filter field) instead of exiting successfully with the error body as output, or crashing with a raw ``RuntimeError`` when ``all_pages`` is enabled.
- job_template - Fix inability to clear ``execution_environment`` by passing an empty string, aligning with the pattern used by other modules (https://github.com/ctrliq/ascender-collection/pull/209).
- job_templates, projects, inventory_sources, organizations roles - stop passing ``custom_virtualenv`` to modules that do not accept it; with ``enforce_defaults`` enabled every item failed with "Unsupported parameters", and the roles' documentation advertised an option that could never work.
- job_wait - correct the ``interval`` description ("in seconds", and drop the reference to nonexistent min/max interval parameters).
- job_wait, ad_hoc_command_wait, project_update, workflow_node_wait, and other wait paths - honor an explicit ``timeout=0`` by aborting immediately instead of waiting forever (0 was treated as "no timeout" by a truthiness check).
- license - fail with a useful error message when the controller rejects a license manifest or pool ID instead of silently reporting success.
- license - report ``changed`` correctly when removing the license with ``state=absent`` (previously always reported ``changed=false``) and fail cleanly if the removal is rejected.
- license - state=absent now checks whether a license is actually present before deleting it, so the module is idempotent and reports ``changed=false`` when no license is installed; previously it always deleted ``/api/v2/config/`` and reported ``changed=true`` on every run, including in check mode.
- license role - stop passing ``eula_accepted``, which the license module does not accept; setting the documented value made the license installation fail with "Unsupported parameters".
- module_utils - wait on ``event_processing_finished`` when the API exposes it (falling back to ``finished``) so job events are fully flushed before a wait returns.
- multiple roles - correct copy-pasted variable names in ``meta/argument_specs.yml`` (bulk_job_launch, jobs_cancel, users, notification_templates, workflow_job_templates, workflow_launch, license, project_update, object_diff); the specs advertised variables the roles never read, so spec-driven usage silently did nothing.
- notification_template - only filter the existence lookup by organization when the ``organization`` parameter is provided; previously the lookup always sent ``organization`` as ``None``, which the API treated as an organization IS NULL filter and caused org-owned templates to never match.
- notification_template - send an explicitly empty ``notification_configuration`` to the API instead of silently dropping it (an empty dict was discarded by a truthiness check).
- organization - correct the ``notification_templates_approvals`` description, which was a copy-paste of the on-start notifications description.
- project - fix ``changed`` being reset to ``false`` after waiting for a project update when a real field change (e.g. ``description``) had already been made in the same run but the SCM revision did not move.
- project_update - document that the returned ``id`` is the project update job's ID, not the project's ID.
- project_update role - honor the documented ``projects`` alias; previously the task was skipped unless ``controller_projects`` was defined, so alias usage silently launched no project updates.
- role - do not apply the ``lookup_organization`` filter to instance group lookups; instance groups have no organization field and the controller rejected the filtered query with HTTP 400, so instance group roles could not be granted together with ``lookup_organization``.
- role - look up teams without the organization filter (as already done for organizations and users), so a team that lives in a different organization than ``lookup_organization`` can be resolved.
- schedule - allow ``unified_job_template`` to be specified by ID or named URL, as the documentation already promised (previously only an exact name match worked).
- schedule - fail with a clear error message instead of a ``TypeError`` traceback when the ``unified_job_template`` cannot be found on the controller.
- schedule - keep the organization filter when looking up labels so that a label name that exists in multiple organizations no longer fails the lookup with "returned 2 items, expected 1", matching the behavior of the job_template module.
- schedule_rrule - Fixed date-based ``end_on`` generating a naive UNTIL value that conflicts with the timezone-aware DTSTART, causing the controller to reject the rule string.
- schedule_rrule, schedule_rruleset - accept an integer ``end_on`` value as documented instead of crashing with a ``TypeError`` (previously only a numeric string worked).
- schedule_rrule, schedule_rruleset - correct the documented value ranges for ``month_day_number``, ``bymonth``, ``bymonthday``, and ``byyearday``, document the accepted ``saturday`` value for day lists, and fix the ``bysetpos`` example value ``forth`` to ``fourth``.
- schedule_rrule, schedule_rruleset - return a list as Ansible lookup plugins are expected to, instead of a bare string. Use ``lookup`` for a single rule string and ``query`` for the list.
- schedule_rruleset - accept ``byweekno`` 53, which is a valid ISO 8601 week number.
- schedule_rruleset lookup - fix ``end_on`` accepting a date so it no longer fails with "RRULE UNTIL values must be specified in UTC when DTSTART is timezone-aware"; the local end date is now converted to UTC before being emitted as the rule's ``UNTIL`` value.
- settings - fail with a clear error message instead of a ``KeyError`` traceback when a setting name does not exist on the controller (for example a typo in ``name`` or in a ``settings`` dict key).
- settings - treat the ``$encrypted$`` placeholder returned by the API for encrypted settings (for example ``AUTH_LDAP_BIND_PASSWORD``) as potentially equal to the desired value, using the same comparison logic as the other modules; previously every run reported ``changed`` and re-submitted the setting.
- subscriptions - fail with the API error details when the controller rejects the request (for example on bad Red Hat credentials) instead of reporting success with a garbage subscription list.
- subscriptions - fix the client side ``filters`` option raising a ``TypeError`` when a subscription field is a non-string (for example an int or bool), and silently including subscriptions when the filtered field is missing or ``None``.
- subscriptions - report ``changed=true`` when the credentials are posted to the controller (the module always stores them for future use), and predict ``changed=true`` in check mode without contacting the subscription service instead of relying on the generic check-mode short circuit, which exited without a ``subscriptions`` key.
- workflow_approval - fail with the API error details when the approve or deny action is rejected by the controller (for example when the step was already approved or denied) instead of silently reporting success.
- workflow_job_template - Fix approval node creation via ``workflow_nodes`` sending extraneous node-level fields to the approval template endpoint, which caused spurious updates on every run and could leak the node timeout value into the approval template (https://github.com/ctrliq/ascender-collection/pull/211).
- workflow_job_template - Fix inability to clear ``inventory`` and ``webhook_credential`` by passing an empty string (https://github.com/ctrliq/ascender-collection/pull/209).
- workflow_job_template - Fixed inline approval node creation via ``workflow_nodes`` silently dropping the ``context_template`` field.
- workflow_job_template - Fixed inline approval node creation via ``workflow_nodes`` silently dropping the ``required_approvals`` and ``on_timeout`` fields.
- workflow_job_template - allow ``survey_spec={}`` to delete an existing survey, matching job_template.
- workflow_job_template - do not run the approval template step for nodes with ``state=absent``; previously the module deleted the node and then crashed with a ``TypeError``.
- workflow_job_template - fail with clear messages instead of ``TypeError`` or ``KeyError`` tracebacks when a node's execution environment, inventory, or unified job template entry cannot be resolved.
- workflow_job_template - fix the example showing node ``credentials`` as plain strings, which the module cannot parse.
- workflow_job_template - move the identifier and execution environment handling out of the field-copy loop, removing up to 14 redundant API lookups per node.
- workflow_job_template - only report ``changed`` for ``destroy_current_nodes`` when at least one workflow node was actually deleted, so runs against a workflow with no existing nodes are idempotent.
- workflow_job_template - only treat a node's existing unified job template as the approval template when it really is one; previously converting a job template node to an approval node overwrote the unrelated job template with the approval fields.
- workflow_job_template - reset the association lookup filter between items so one credential's organization no longer leaks into the next lookup, apply empty association lists so stale links are removed, and run the node association update once instead of once per association type.
- workflow_job_template - send approval node ``timeout=0`` and empty descriptions instead of dropping them.
- workflow_job_template - stop sending the node ``state`` value to the API; it made every run report changed for nodes with an explicit ``state=present``.
- workflow_job_template_node - Mark ``artifact_key`` in ``condition_nodes`` as ``no_log=False`` to fix validate-modules sanity failure.
- workflow_job_template_node - change ``verbosity`` to ``type=int`` with integer choices to match the API, which stores it as an integer; previously the string-typed parameter never matched the server value, causing the module to report ``changed`` on every run even when nothing changed.
- workflow_job_template_node - do not re-apply node associations to the approval template endpoint, which caused a spurious 404 failure when ``approval_node`` was combined with ``success_nodes`` or other associations.
- workflow_job_template_node - fail with a clear error message instead of a ``TypeError`` traceback when ``unified_job_template`` cannot be found.
- workflow_job_template_node - send valid falsy field values such as ``all_parents_must_converge=false``, ``diff_mode=false``, ``verbosity=0``, ``forks=0``, or empty strings to the API instead of silently dropping them.
- workflow_job_template_node - when adding ``approval_node`` to a node that currently points at a regular job template, create the approval template instead of corrupting the existing job template with approval fields.
- workflow_job_templates role - do not fail node creation for workflows without an ``organization`` key; the schema tasks dereferenced it without a final default.
- workflow_job_templates role - link workflow nodes when the workflows are passed via the documented ``workflow_job_templates`` alias; previously the node loop always used ``controller_workflows`` (default empty), so the templates were created but no nodes were linked.
- workflow_job_templates role - report the async node task's changed status using the collection-wide pattern instead of an inverted expression, and guard the cleanup loop so a node creation failure is not masked by an undefined register in the always block.
- workflow_node_wait - correct the module description, which claimed the module approves approval nodes; it only waits for a node's job to finish. Also fix the ``interval`` typo and the ``timeout`` wording.
