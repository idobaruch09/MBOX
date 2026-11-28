
class Message:
    """ Message class , includes the name(who sent), the text of the message, the time of the message
    , who needs to get the message, the file-data and it's type"""

    def __init__(self, msg_date=None, sender="", info="", to="", attachments=None, subject="", encoding=None):
        self.encoding = encoding
        self.msg_date = msg_date
        self.sender = sender
        self.subject = subject
        self.info = info
        self.to = to
        self.attachments = [] #each parameter is a tuple - (data, file_name, category, file_type,encoding)
        if attachments is not None:
            self.attachments.append(attachments)
        self.scan_report = "No report"

    def set_info(self, info):
        self.info = info
    def set_to(self, to):
        self.to = to
    def set_date(self, date):
        self.msg_date = date
    def set_data(self, data):
        self.attachments = data
    def set_file_type(self, file_type):
        self.file_type = file_type
    def set_scan_report(self, scan_report):
        self.scan_report = scan_report
    def set_sender(self, sender):
        self.sender = sender
    def set_attachments(self, date):
        self.msg_date = date
    def add_attachment(self, data):
        self.attachments.append(data)
    def set_subject(self, subject):
        self.subject = subject
    def set_encoding(self, encoding):
        self.encoding = encoding

    def get_date(self):
        return self.msg_date
    def get_info(self):
        return self.info
    def get_to(self):
        return self.to
    def get_attachments(self):
        return self.attachments
    def get_file_type(self):
        return self.file_type
    def get_scan_report(self):
        return self.scan_report
    def get_sender(self):
        return self.sender
    def get_subject(self):
        return self.subject
    def get_encoding(self):
        return self.encoding


    def show(self): #temporary
        return f"{self.info}\n\n{self.attachments}"

 
    def __repr__(self):
        return f"{self.msg_date}\nFrom: {self.name}\n\nScan report: {self.scan_report}\n\n{self.info}\n\nTo: {self.to}\n"



