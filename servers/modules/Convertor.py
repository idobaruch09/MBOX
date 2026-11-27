from classes.msg_class import Message


def analyze_msg(lines):
    boundary = ""
    for line in lines:
        if "boundary=" in line:
            boundary = line.split("boundary=")[1].strip()[1:-1]
    if boundary == "":
        # in case there are no boundaries
        msg = Message()
        msg.set_sender(lines[0].split("<")[-1].strip().strip(">"))
        msg.set_to(lines[1].split("<")[-1].strip().strip(">"))
        msg.set_subject(lines[2].split(":")[1][1:].strip())
        msg.set_date(lines[3].replace("Date: ", "")[1:].strip())
        info = "".join(lines[:4])
        msg.set_info(info)

        return parts_handler([lines[4:]], msg)
    else:
        boundaries_index = []
        parts = []
        part = []
        for index, line in enumerate(lines):
            if boundary in line:
                parts.append(part)
                part = []
                boundaries_index.append(index)
            else:
                part.append(line)
        #print(f"here:  {parts}")
        msg = Message()
        msg.set_sender(parts[0][0].split("<")[-1].strip().strip(">"))
        msg.set_to(parts[0][1].split("<")[-1].strip().strip(">"))
        msg.set_subject(parts[0][2].split(":")[1][1:].strip())
        msg.set_date(parts[0][3].replace("Date: ", "")[1:].strip())
        info = "".join(parts[0])
        msg.set_info(info)
        return parts_handler(parts[2:], msg) #without: from, to, subject, date

    return None

def parts_handler(parts, msg):
    OPTIONS_CATEGORIES = {"text": ["plain"], "image": ["png","jpeg"], "application": ["pdf","zip"], "video": ["mp4"], "audio": ["mpeg"]}
    contents = []
    for part in parts:
        data_part = False

        # [category, type, file_name, attachment/inline, encoding, data]
        #concludes default options
        content = {"category": None, "type": None, "file_name" : None, "disposition": "inline", "encoding": "utf-8", "data": None}

        data = ""
        for line in part:
            if line.strip() == "" or line.strip() == "\n":
                #print(1)
                data_part = True
            elif data_part:
                #print(2)
                data += line
            elif "Content-Type: multipart/mixed;" in line:
                pass
            elif "Content-Type:" in line:
                #print(3)
                arguments = line.split(" ")[1:3]
                #print(arguments)
                file_name = arguments[1].split("=")[1].strip()[1:-1] # can also be charset
                category, type = arguments[0].strip(";").split("/")
                #print(category)
                print(type)
                if category in OPTIONS_CATEGORIES and type in OPTIONS_CATEGORIES[category]:
                    content["category"] = category
                    content["type"] = type
                    content["file_name"] = file_name
                else:
                    print(f"{category} or {type} are not supported")

            elif "Content-Disposition:" in line:
                #print(4)
                disposition = line.split(" ")[1].strip().strip(";")       #format, inline/attachment
                content["disposition"] = disposition
                #print(disposition)
            elif "Content-Transfer-Encoding:" in line:
                #print(5)
                encoding = line.split(" ")[1].strip()
                content["encoding"] = encoding
                #print(encoding)
        content["data"] = data

        
        contents.append(content)
    return transfer(contents, msg)

def transfer(contents, msg): #TODO: inserts each content into a Message content
    info = msg.get_info()

    for content in contents:
        if content["disposition"] == "inline":
            info += "\n"
            info += content["data"]
        if content["disposition"] == "attachment":
            msg.add_attachment((content["data"], content["file_name"], content["type"]))
    msg.set_info(info)
    return msg


def convert_to_msg(lines):
    msg = analyze_msg(lines)
    return msg

def convert_from_msg(msg):
    pass

def seperate_msg(msg):
    pass

def extract_headers(info):
    headers = []
    lines = info.split("\n")
    for line in lines[:4]:
        headers.append(line.strip())





#with open("../da.txt", "r") as f:
    #text = f.readlines()
    #print(text)
    #msg = analyze_msg(text)

    #print(msg.show())
    #print(parts)
    #print(parts_handler(parts))