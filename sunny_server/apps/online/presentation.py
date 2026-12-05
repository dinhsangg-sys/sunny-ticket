"""Display-only corrections; never rewrite booked ticket/pricing snapshots."""
import re


def english_ticket_label(value):
    value=str(value or '')
    names={'eco':'Eco Class','high':'High Class','vip':'VIP Class'}
    value=re.sub(r'\b(eco|high|vip)\s+clas(?:s)?\b',lambda m:names[m[1].lower()],value,flags=re.I)
    parts=value.split(' · ')
    parts=[names.get(part.strip().lower(),part) for part in parts]
    audiences={'người lớn':'Adult','trẻ em':'Child','người cao tuổi':'Senior','adult':'Adult','child':'Child','senior':'Senior'}
    if len(parts)>1:parts[-1]=audiences.get(parts[-1].strip().lower(),parts[-1])
    return ' · '.join(parts)
