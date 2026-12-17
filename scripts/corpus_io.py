def blocks(path):
    meta={};rows=[]
    for line in path.read_text().splitlines()+['']:
        if line.startswith('# ') and ' = ' in line:
            k,v=line[2:].split(' = ',1);meta[k]=v
        elif line.strip() and not line.startswith('#'):rows.append(line.split('\t'))
        elif rows or ('targets' in meta and not line.strip()):
            yield meta,rows;meta={};rows=[]
