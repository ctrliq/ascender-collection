from __future__ import absolute_import, division, print_function

__metaclass__ = type

import pytest

from ascender.main.models import AdHocCommand, InstanceGroup


@pytest.mark.django_db
def test_ad_hoc_command_instance_groups(run_module, admin_user, inventory, machine_credential):
    # created in the opposite order to the one asked for, so an id-ordered result would not pass
    second = InstanceGroup.objects.create(name='second-choice')
    first = InstanceGroup.objects.create(name='first-choice')

    module_args = dict(inventory=inventory.name, credential=machine_credential.name, module_name='ping')
    result = run_module('ad_hoc_command', dict(module_args, instance_groups=['first-choice', str(second.id)]), admin_user)
    assert not result.get('failed', False), result.get('msg', result)
    assert result['changed']
    assert list(AdHocCommand.objects.get(id=result['id']).instance_groups.all()) == [first, second]

    result = run_module('ad_hoc_command', dict(module_args), admin_user)
    assert not result.get('failed', False), result.get('msg', result)
    assert not AdHocCommand.objects.get(id=result['id']).instance_groups.exists()
