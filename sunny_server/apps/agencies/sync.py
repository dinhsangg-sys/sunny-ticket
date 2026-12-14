"""Synchronize legacy names without rewriting every agency on each ticket sale."""
from .models import Agency


def sync_agencies(rows):
    names={str(row['id']):str(row.get('name','')) for row in rows}
    if not names:return
    existing=Agency.objects.in_bulk(names,field_name='legacy_id')
    missing=[];changed=[]
    for key,name in names.items():
        obj=existing.get(key)
        if obj is None:missing.append(Agency(legacy_id=key,name=name))
        elif obj.name!=name:
            obj.name=name;changed.append(obj)
    if missing:Agency.objects.bulk_create(missing,batch_size=500)
    if changed:Agency.objects.bulk_update(changed,['name'],batch_size=500)
