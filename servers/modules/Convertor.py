from classes.msg_class import Message
import random

OPTIONS_CATEGORIES = {"text": ["plain"], "image": ["png","jpeg"], "application": ["pdf","zip"], "video": ["mp4"], "audio": ["mpeg"]}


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

def transfer(contents, msg):
    info = msg.get_info()

    for content in contents:
        if content["disposition"] == "inline":
            info += "\n"
            try:
                info += content["data"].decode(content["encoding"])
            except:
                info += content["data"]

        if content["disposition"] == "attachment":
            msg.add_attachment((content["data"], content["file_name"], content["category"], content["type"], content["encoding"]))
    msg.set_info(info)
    msg.set_encoding("utf-8")
    return msg


def convert_to_msg(lines):
    msg = analyze_msg(lines)
    return msg

def convert_from_msg(msg):
    lines = context_builder(msg)
    return lines

def context_builder(msg):
    attachments = msg.get_attachments()
    headers = extract_headers(msg.get_info())
    if attachments == []:
        text = "\n".join(msg.get_info().split("\n")[4:])
        data = text_builder(text, msg.get_encoding())
        context = headers + "\n" + data + "\n."
        #print(context)
        print(context)
        return context.split("\n")
    else:
        context = headers + "\n"
        boundary = f"BOUNDARY_{random.randint(1000, 5000)}"
        content_type =  f"Content-Type: multipart/mixed; boundary=\"{boundary}\""
        context += content_type + "\n\n"

        #adds the inline
        text = "\n".join(msg.get_info().split("\n")[4:])
        context += f"--{boundary}\n" + text_builder(text, msg.get_encoding()) + "\n"

        for attachment in attachments:
            context += f"--{boundary}\n" + attachment_builder(attachment) + "\n"
        context += f"--{boundary}--\n" + "."
        #print(context)
        return context.split("\n")



def attachment_builder(attachment):
    data, file_name, category, type, encoding = attachment
    content_type = f"Content-Type: {category}/{type}; name=\"{file_name}\""
    Content_Disposition = f"Content-Disposition: attachment; filename=\"{file_name}\""
    Content_Transfer_Encoding = f"Content-Transfer-Encoding: {encoding}"
    context = content_type + "\n" + Content_Disposition + "\n" + Content_Transfer_Encoding + "\n\n" + data
    return context


def text_builder(text, encoding): #only the text, no headers
    content_type = f"Content-Type: text/plain; charset=\"{encoding}\""
    text = content_type + "\n" + text
    return text


def extract_headers(info):
    headers = []
    lines = info.split("\n")
    for line in lines[:4]:
        headers.append(line.strip())
    return "\n".join(headers)






with open("../sa.txt", "r") as f:
    text = f.readlines()[:-1]
    print(text)
    msg = analyze_msg(text)
    print(msg.show())

    print("\n\n\n")
    result = convert_from_msg(msg)
    print("\n".join(result))


