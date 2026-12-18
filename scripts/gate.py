from scripts.flow import require, digest


def validate(report, source, product, final=False):
    require(report['source'] == digest(source) and report['product'] == digest(product),
            'Stale inputs')
    require(report['auditor'].strip() and report['executor'].strip()
            and report['auditor'] != report['executor'], 'Self review')
    for i in range(1, 9):
        require(report['checks'][f'Q{i:02}'].strip(), 'Missing evidence')
    for key in ('critical', 'major', 'minor', 'warning'):
        count = report[key]
        require(type(count) is int and count >= 0, 'Invalid count')
        if key == 'warning':
            require(len(report['exceptions']) == count and
                    all(x['evidence'].strip() and (not final or x['owner_approval'].strip())
                        for x in report['exceptions']), 'Unresolved warning')
        else:
            require(count <= (3 if not final and key == 'minor' else 0), key)
    require(len(report['tickets']) == report['minor'] and all(report['tickets']), 'Tickets')
