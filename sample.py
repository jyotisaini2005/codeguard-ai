password = "admin123"


def add(item, bucket=[]):
    bucket.append(item)
    return bucket


def run(text):
    try:
        if text == None:
            return 0
        return eval(text)
    except:
        return 10 / 0
