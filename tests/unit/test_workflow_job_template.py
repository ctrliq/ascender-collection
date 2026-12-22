from __future__ import absolute_import, division, print_function

__metaclass__ = type

import pytest

from ascender.main.models import WorkflowJobTemplate, WorkflowJobTemplateNode, WorkflowJob, JobTemplate, NotificationTemplate


@pytest.mark.django_db
def test_create_workflow_job_template(run_module, admin_user, organization, survey_spec):
    result = run_module(
        'workflow_job_template',
        {
            'name': 'foo-workflow',
            'organization': organization.name,
            'extra_vars': {'foo': 'bar', 'another-foo': {'barz': 'bar2'}},
            'survey_spec': survey_spec,
            'survey_enabled': True,
            'state': 'present',
            'job_tags': '',
            'skip_tags': '',
        },
        admin_user,
    )
    assert not result.get('failed', False), result.get('msg', result)

    wfjt = WorkflowJobTemplate.objects.get(name='foo-workflow')
    assert wfjt.extra_vars == '---\nanother-foo:\n  barz: bar2\nfoo: bar'

    result.pop('invocation', None)
    assert result == {"name": "foo-workflow", "id": wfjt.id, "changed": True}

    assert wfjt.organization_id == organization.id
    assert wfjt.survey_spec == survey_spec


@pytest.mark.django_db
def test_create_modify_no_survey(run_module, admin_user, organization, survey_spec):
    result = run_module(
        'workflow_job_template',
        {
            'name': 'foo-workflow',
            'organization': organization.name,
            'job_tags': '',
            'skip_tags': '',
        },
        admin_user,
    )
    assert not result.get('failed', False), result.get('msg', result)
    assert result.get('changed', False), result

    wfjt = WorkflowJobTemplate.objects.get(name='foo-workflow')
    assert wfjt.organization_id == organization.id
    assert wfjt.survey_spec == {}
    result.pop('invocation', None)
    assert result == {"name": "foo-workflow", "id": wfjt.id, "changed": True}

    result = run_module('workflow_job_template', {'name': 'foo-workflow', 'organization': organization.name}, admin_user)
    assert not result.get('failed', False), result.get('msg', result)
    assert not result.get('changed', True), result


@pytest.mark.django_db
def test_survey_spec_only_changed(run_module, admin_user, organization, survey_spec):
    wfjt = WorkflowJobTemplate.objects.create(organization=organization, name='foo-workflow', survey_enabled=True, survey_spec=survey_spec)
    result = run_module('workflow_job_template', {'name': 'foo-workflow', 'organization': organization.name, 'state': 'present'}, admin_user)
    assert not result.get('failed', False), result.get('msg', result)
    assert not result.get('changed', True), result
    wfjt.refresh_from_db()
    assert wfjt.survey_spec == survey_spec

    survey_spec['description'] = 'changed description'

    result = run_module(
        'workflow_job_template', {'name': 'foo-workflow', 'organization': organization.name, 'survey_spec': survey_spec, 'state': 'present'}, admin_user
    )
    assert not result.get('failed', False), result.get('msg', result)
    assert result.get('changed', True), result
    wfjt.refresh_from_db()
    assert wfjt.survey_spec == survey_spec


@pytest.mark.django_db
def test_survey_spec_missing_field(run_module, admin_user, organization, survey_spec):
    wfjt = WorkflowJobTemplate.objects.create(organization=organization, name='foo-workflow', survey_enabled=True, survey_spec=survey_spec)
    result = run_module('workflow_job_template', {'name': 'foo-workflow', 'organization': organization.name, 'state': 'present'}, admin_user)
    assert not result.get('failed', False), result.get('msg', result)
    assert not result.get('changed', True), result
    wfjt.refresh_from_db()
    assert wfjt.survey_spec == survey_spec

    del survey_spec['description']

    result = run_module(
        'workflow_job_template', {'name': 'foo-workflow', 'organization': organization.name, 'survey_spec': survey_spec, 'state': 'present'}, admin_user
    )
    assert result.get('failed', True)
    assert result.get('msg') == "Failed to update survey: Field 'description' is missing from survey spec."


@pytest.mark.django_db
def test_associate_only_on_success(run_module, admin_user, organization, project):
    wfjt = WorkflowJobTemplate.objects.create(
        organization=organization,
        name='foo-workflow',
        # survey_enabled=True, survey_spec=survey_spec
    )
    create_kwargs = dict(
        notification_configuration={'url': 'http://www.example.com/hook', 'headers': {'X-Custom-Header': 'value123'}, 'password': 'bar'},
        notification_type='webhook',
        organization=organization,
    )
    nt1 = NotificationTemplate.objects.create(name='nt1', **create_kwargs)
    nt2 = NotificationTemplate.objects.create(name='nt2', **create_kwargs)

    wfjt.notification_templates_error.add(nt1)

    # test preservation of error NTs when success NTs are added
    result = run_module(
        'workflow_job_template', {'name': 'foo-workflow', 'organization': organization.name, 'notification_templates_success': ['nt2']}, admin_user
    )
    assert not result.get('failed', False), result.get('msg', result)
    assert result.get('changed', True), result

    assert list(wfjt.notification_templates_success.values_list('id', flat=True)) == [nt2.id]
    assert list(wfjt.notification_templates_error.values_list('id', flat=True)) == [nt1.id]

    # test removal to empty list
    result = run_module('workflow_job_template', {'name': 'foo-workflow', 'organization': organization.name, 'notification_templates_success': []}, admin_user)
    assert not result.get('failed', False), result.get('msg', result)
    assert result.get('changed', True), result

    assert list(wfjt.notification_templates_success.values_list('id', flat=True)) == []
    assert list(wfjt.notification_templates_error.values_list('id', flat=True)) == [nt1.id]


@pytest.mark.django_db
def test_workflow_launch_with_prompting(run_module, admin_user, organization, inventory):
    WorkflowJobTemplate.objects.create(
        name='foo-workflow-launch-test',
        organization=organization,
        ask_variables_on_launch=True,
        ask_inventory_on_launch=True,
        ask_tags_on_launch=True,
        ask_skip_tags_on_launch=True,
    )
    result = run_module(
        'workflow_launch',
        dict(
            name='foo-workflow-launch-test',
            inventory=inventory.name,
            wait=False,
            extra_vars={"var1": "My First Variable", "var2": "My Second Variable", "var3": "My Third Variable"},
            tags=["my_tag"],
            skip_tags=["your_tag", "their_tag"],
        ),
        admin_user,
    )
    assert result.get('changed', True), result

    job = WorkflowJob.objects.get(id=result['id'])
    assert job.extra_vars == '{"var1": "My First Variable", "var2": "My Second Variable", "var3": "My Third Variable"}'
    assert job.inventory == inventory
    assert job.job_tags == "my_tag"
    assert job.skip_tags == "your_tag,their_tag"


@pytest.mark.django_db
def test_delete_with_spec(run_module, admin_user, organization, survey_spec):
    WorkflowJobTemplate.objects.create(organization=organization, name='foo-workflow', survey_enabled=True, survey_spec=survey_spec)
    result = run_module('workflow_job_template', {'name': 'foo-workflow', 'organization': organization.name, 'state': 'absent'}, admin_user)
    assert not result.get('failed', False), result.get('msg', result)
    assert result.get('changed', True), result

    assert WorkflowJobTemplate.objects.filter(name='foo-workflow', organization=organization).count() == 0


@pytest.fixture
def node_job_template(project, inventory):
    return JobTemplate.objects.create(project=project, inventory=inventory, playbook='helloworld.yml', name='foo-jt')


def conditional_workflow_nodes(condition_nodes):
    return [
        {
            'identifier': 'node-a',
            'unified_job_template': {'name': 'foo-jt', 'type': 'job_template'},
            'max_retries': 2,
            'related': {'condition_nodes': condition_nodes},
        },
        {
            'identifier': 'node-b',
            'unified_job_template': {'name': 'foo-jt', 'type': 'job_template'},
            'related': {},
        },
    ]


def run_conditional_workflow(run_module, admin_user, organization, condition_nodes):
    result = run_module(
        'workflow_job_template',
        {
            'name': 'foo-workflow',
            'organization': organization.name,
            'workflow_nodes': conditional_workflow_nodes(condition_nodes),
            'state': 'present',
        },
        admin_user,
    )
    assert not result.get('failed', False), result.get('msg', result)
    return result


@pytest.mark.django_db
def test_workflow_nodes_max_retries_and_condition_nodes(run_module, admin_user, organization, node_job_template):
    run_conditional_workflow(
        run_module,
        admin_user,
        organization,
        [{'identifier': 'node-b', 'trigger': 'always', 'artifact_key': 'deploy_ok', 'operator': 'eq', 'expected_value': True}],
    )

    wfjt = WorkflowJobTemplate.objects.get(name='foo-workflow')
    node_a = WorkflowJobTemplateNode.objects.get(workflow_job_template=wfjt, identifier='node-a')
    node_b = WorkflowJobTemplateNode.objects.get(workflow_job_template=wfjt, identifier='node-b')

    assert node_a.max_retries == 2

    link = node_a.condition_links_from.get()
    assert link.to_node_id == node_b.id
    assert link.trigger == 'always'
    assert link.artifact_key == 'deploy_ok'
    assert link.operator == 'eq'
    # non string values are JSON encoded, the same way the API stores them
    assert link.expected_value == 'true'


@pytest.mark.django_db
def test_workflow_nodes_condition_nodes_are_updated(run_module, admin_user, organization, node_job_template):
    run_conditional_workflow(
        run_module,
        admin_user,
        organization,
        [{'identifier': 'node-b', 'artifact_key': 'deploy_ok', 'expected_value': 'yes'}],
    )

    result = run_conditional_workflow(
        run_module,
        admin_user,
        organization,
        [{'identifier': 'node-b', 'trigger': 'failure', 'artifact_key': 'deploy_ok', 'operator': 'ne', 'expected_value': 'no'}],
    )
    assert result.get('changed', False), result

    wfjt = WorkflowJobTemplate.objects.get(name='foo-workflow')
    node_a = WorkflowJobTemplateNode.objects.get(workflow_job_template=wfjt, identifier='node-a')
    link = node_a.condition_links_from.get()
    assert link.trigger == 'failure'
    assert link.operator == 'ne'
    assert link.expected_value == 'no'


@pytest.mark.django_db
def test_workflow_nodes_condition_nodes_are_removed(run_module, admin_user, organization, node_job_template):
    run_conditional_workflow(
        run_module,
        admin_user,
        organization,
        [{'identifier': 'node-b', 'artifact_key': 'deploy_ok', 'expected_value': 'yes'}],
    )

    run_conditional_workflow(run_module, admin_user, organization, [])

    wfjt = WorkflowJobTemplate.objects.get(name='foo-workflow')
    node_a = WorkflowJobTemplateNode.objects.get(workflow_job_template=wfjt, identifier='node-a')
    assert node_a.condition_links_from.count() == 0


@pytest.mark.django_db
def test_workflow_allow_overwrite_flow_vars_on_relaunch(run_module, admin_user, organization):
    module_args = {'name': 'foo-workflow', 'organization': organization.name, 'allow_overwrite_flow_vars_on_relaunch': True}
    result = run_module('workflow_job_template', dict(module_args), admin_user)
    assert not result.get('failed', False), result.get('msg', result)
    assert result['changed']
    assert WorkflowJobTemplate.objects.get(name='foo-workflow').allow_overwrite_flow_vars_on_relaunch

    result = run_module('workflow_job_template', dict(module_args), admin_user)
    assert not result.get('failed', False), result.get('msg', result)
    assert not result['changed']

    result = run_module('workflow_job_template', dict(module_args, allow_overwrite_flow_vars_on_relaunch=False), admin_user)
    assert result['changed']
    assert not WorkflowJobTemplate.objects.get(name='foo-workflow').allow_overwrite_flow_vars_on_relaunch


@pytest.mark.django_db
def test_workflow_nodes_condition_link_moves_to_success(run_module, admin_user, organization, node_job_template):
    run_conditional_workflow(
        run_module,
        admin_user,
        organization,
        [{'identifier': 'node-b', 'artifact_key': 'deploy_ok', 'expected_value': 'yes'}],
    )

    # related lists every link leaving the node, so leaving condition_nodes out drops the
    # conditional link, and the success link to the same node is not refused
    nodes = conditional_workflow_nodes([])
    nodes[0]['related'] = {'success_nodes': [{'identifier': 'node-b'}]}
    result = run_module('workflow_job_template', {'name': 'foo-workflow', 'organization': organization.name, 'workflow_nodes': nodes}, admin_user)
    assert not result.get('failed', False), result.get('msg', result)

    wfjt = WorkflowJobTemplate.objects.get(name='foo-workflow')
    node_a = WorkflowJobTemplateNode.objects.get(workflow_job_template=wfjt, identifier='node-a')
    assert node_a.condition_links_from.count() == 0
    assert list(node_a.success_nodes.values_list('identifier', flat=True)) == ['node-b']


def linked_workflow_nodes(edge_type):
    return [
        {'identifier': 'node-a', 'unified_job_template': {'name': 'foo-jt', 'type': 'job_template'}, 'related': {edge_type: [{'identifier': 'node-b'}]}},
        {'identifier': 'node-b', 'unified_job_template': {'name': 'foo-jt', 'type': 'job_template'}, 'related': {}},
    ]


@pytest.mark.django_db
def test_workflow_nodes_edge_moves_to_another_type(run_module, admin_user, organization, node_job_template):
    for edge_type in ('success_nodes', 'always_nodes'):
        result = run_module(
            'workflow_job_template',
            {'name': 'foo-workflow', 'organization': organization.name, 'workflow_nodes': linked_workflow_nodes(edge_type)},
            admin_user,
        )
        assert not result.get('failed', False), result.get('msg', result)

    wfjt = WorkflowJobTemplate.objects.get(name='foo-workflow')
    node_a = WorkflowJobTemplateNode.objects.get(workflow_job_template=wfjt, identifier='node-a')
    assert node_a.success_nodes.count() == 0
    assert list(node_a.always_nodes.values_list('identifier', flat=True)) == ['node-b']


@pytest.mark.django_db
def test_workflow_nodes_graph_changes_direction(run_module, admin_user, organization, node_job_template):
    def chain(first, second, third):
        return [
            {'identifier': first, 'unified_job_template': {'name': 'foo-jt', 'type': 'job_template'}, 'related': {'success_nodes': [{'identifier': second}]}},
            {'identifier': second, 'unified_job_template': {'name': 'foo-jt', 'type': 'job_template'}, 'related': {'success_nodes': [{'identifier': third}]}},
            {'identifier': third, 'unified_job_template': {'name': 'foo-jt', 'type': 'job_template'}, 'related': {}},
        ]

    # a -> b -> c turned into c -> b -> a. Synced node by node, the new link from c is checked
    # while b still links to c, and the controller refuses it as a cycle.
    for workflow_nodes in (chain('a', 'b', 'c'), chain('c', 'b', 'a')):
        result = run_module('workflow_job_template', {'name': 'foo-workflow', 'organization': organization.name, 'workflow_nodes': workflow_nodes}, admin_user)
        assert not result.get('failed', False), result.get('msg', result)

    wfjt = WorkflowJobTemplate.objects.get(name='foo-workflow')
    nodes = {node.identifier: node for node in WorkflowJobTemplateNode.objects.filter(workflow_job_template=wfjt)}
    assert list(nodes['c'].success_nodes.values_list('identifier', flat=True)) == ['b']
    assert list(nodes['b'].success_nodes.values_list('identifier', flat=True)) == ['a']
    assert nodes['a'].success_nodes.count() == 0


@pytest.mark.django_db
def test_workflow_allow_force_node_success_on_relaunch(run_module, admin_user, organization):
    module_args = {'name': 'foo-workflow', 'organization': organization.name}
    result = run_module('workflow_job_template', dict(module_args, allow_force_node_success_on_relaunch=True), admin_user)
    assert not result.get('failed', False), result.get('msg', result)
    assert result['changed']
    assert WorkflowJobTemplate.objects.get(name='foo-workflow').allow_force_node_success_on_relaunch is True

    # leaving it out keeps what is stored
    result = run_module('workflow_job_template', dict(module_args), admin_user)
    assert not result.get('failed', False), result.get('msg', result)
    assert not result['changed']
    assert WorkflowJobTemplate.objects.get(name='foo-workflow').allow_force_node_success_on_relaunch is True

    result = run_module('workflow_job_template', dict(module_args, allow_force_node_success_on_relaunch=False), admin_user)
    assert not result.get('failed', False), result.get('msg', result)
    assert result['changed']
    assert WorkflowJobTemplate.objects.get(name='foo-workflow').allow_force_node_success_on_relaunch is False
