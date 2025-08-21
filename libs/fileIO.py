from json import dumps, loads
def writeToJson(fileName, content):
    with open(fileName, 'w') as f:
        f.write(dumps(content,indent=4, ensure_ascii=False))