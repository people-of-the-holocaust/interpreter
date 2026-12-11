#Imports
from supabase import create_client, Client
from dotenv import load_dotenv
import os

#Grab URL from local enviroment.
# DATABASE_URL = os.getenv("DATABASE_URL")
load_dotenv()

#Encyclopedia class
class Encyclopedia:
    #List of Volumes, will always be Volumes class
    volumesList = None

    #Constructor for Encyclopedia
    def __init__(self):
        self.volumesList = []
    
    #Function to add a volume to the volumesList
    def addVolume(self, newVol):
        self.volumesList.append(newVol)
    
    #Function that inserts a list of this node's Actions into the database.
    #def insertIntoDatabase(self):

    
#Page class (Used in Encyclopedia)
class Volume:
    volumeNumber = None
    volumeURL = None
    title = None
    #List of articles in the Volume. Always will be Articles class
    articlesList = None
    citation = None

    #Constructor for Volume
    def __init__(self, volNum, volURL, title):
        self.volumeNumber = volNum
        self.volumeURL = volURL
        self.title = title
        self.articlesList = []

    #Function to add article to articlesList
    def addArticle(self, newArticle):
        self.articlesList.append(newArticle)

    #Function for returning list of People objects under a Page.
    def getActions (self):
        outputActions = []
        for article in self.articlesList:
            outputActions.extend(article.getActions())
        return outputActions
    
    #Function that inserts a list of this node's Actions into the database.
    #Copy of the function used in Encyclopedia.
    #def insertIntoDatabase(self):
 

#Article class (under Volume)
class Article:
    title = None
    text = None
    documentNumber = None
    #List of key sentences in the Article. Always will be Sentences Class
    paragraphList = None
    link = None
    lid = None

    #Constructor for Article
    def __init__(self, title, text, docNum, link, lid):
        self.title = title
        self.text = text
        self.documentNumber = docNum
        self.paragraphList = []
        self.link = link
        self.lid = lid

    #Function to add key sentence to sentsList
    def addParagraph(self, newParagraph):
        self.paragraphList.append(newParagraph)


#Paragraph class (under Article)
class Paragraph:
    parid = None
    personids = None
    text = None
    sentsList = None

    #Constructor for Paragraph
    def __init__(self, text, parid):
        self.text = text
        self.parid = parid
        self.sentsList = []
        self.personids = {}

    #Function to add key sentence to sentsList
    def addSent(self, newSent):
        self.sentsList.append(newSent)

    def gatherPersonIds(self):
        for sent in self.sentsList:
            self.personids.update(sent.pids)

    def getPersonIds(self):
        if self.personids == {}:
            self.gatherPersonIds()
        return self.personids
    


#Sentences class (under Articles)
class Sentence:
    text = None
    #List of ID numbers for names that appear in the sentence. Always will be numbers.
    pids = None
    #List of persons in a sentence. Always will be filled with Persons Class.


    #Constructor for Sentence
    def __init__(self, text, pids):
        self.text = text
        self.pids = pids

