#Imports
from supabase import create_client, Client
from dotenv import load_dotenv
import numpy as np
import pandas as pd
import os

#Grab URL from local enviroment.
# DATABASE_URL = os.getenv("DATABASE_URL")
load_dotenv()

#Encyclopedia class
class Encyclopedia:
    people_set = set()
    lid_set = set()
    #List of Volumes, will always be Volumes class
    volumesList = None

    #Constructor for Encyclopedia
    def __init__(self):
        self.volumesList = []
    
    #Function to add a volume to the volumesList
    def addVolume(self, newVol):
        self.volumesList.append(newVol)
    
    def gatherPersonIds(self):
        for volume in self.volumesList:
            self.people_set.update(volume.gatherPersonIds())

    def gatherLids(self):
        for volume in self.volumesList:
            self.lid_set.update(volume.gatherLids())

    def insertIntoDatabase(self, ppl_df, location_df):
        self.gatherPersonIds()
        print(self.people_set)
        filtered_df = ppl_df[ppl_df.index.isin(self.people_set)].copy()
        filtered_df["PID"] = filtered_df.index
        filtered_df.to_csv("people_database.csv", index=False)
        self.gatherLids()
        filtered_df = location_df[location_df.index.isin(self.lid_set)].copy()
        filtered_df["LID"] = filtered_df.index
        filtered_df.to_csv("location_database.csv", index=False)


        
        para_arr = []
        article_arr = []
        vol_arr = []
        people_men_arr = []
        for volume in self.volumesList:
            volume.insertIntoDatabase(para_arr, article_arr, vol_arr, people_men_arr)
        pd.DataFrame(para_arr, columns=["parid", "artid", "position", "start", "end", "text"]).to_csv("paragraph_database.csv", index=False)
        pd.DataFrame(article_arr, columns=["artid", "vid", "lid", "title", "url"]).to_csv("article_database.csv", index=False)
        pd.DataFrame(vol_arr, columns=["vid", "title", "citation", "url"]).to_csv("volume_database.csv", index=False)
        pd.DataFrame(people_men_arr, columns=["paraid", "pid"]).to_csv("where_people_mentioned_database.csv", index=False)


    
#Page class (Used in Encyclopedia)
class Volume:
    volumeNumber = None
    volumeURL = None
    title = None
    #List of articles in the Volume. Always will be Articles class
    articlesList = None
    citation = None
    personids = set()
    lidset = set()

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
    
    def gatherPersonIds(self):
        for article in self.articlesList:
            self.personids.update(article.gatherPersonIds())
        return self.personids

    def gatherLids(self):
        for article in self.articlesList:
            self.lidset.add(article.gatherLids())
        return self.lidset
    

    def insertIntoDatabase(self, para_arr, article_arr, vol_arr, people_men_arr):
        print(f"Volnum: {self.volumeNumber} VolURL: {self.volumeURL}")
        for article in self.articlesList:
            article.insertIntoDatabase(para_arr, article_arr, people_men_arr, self.volumeNumber)
        vol_arr.append(np.array([self.volumeNumber, self.title, self.citation, self.volumeURL]))
        return
        
 

#Article class (under Volume)
class Article:
    title = None
    text = None
    documentNumber = None
    #List of key sentences in the Article. Always will be Sentences Class
    paragraphList = None
    link = None
    lid = None
    personids = set()

    #Constructor for Article
    def __init__(self, title, text, docNum, link, lid):
        self.title = title
        self.text = text
        self.documentNumber = docNum
        self.paragraphList = []
        self.link = link
        self.lid = int(lid)

    def gatherPersonIds(self):
        for paragraph in self.paragraphList:
            self.personids.update(paragraph.getPersonIds())
        return self.personids

    #Function to add key sentence to sentsList
    def addParagraph(self, newParagraph):
        self.paragraphList.append(newParagraph)

    def gatherLids(self):
        return self.lid

    def insertIntoDatabase(self, para_arr, article_arr, people_men_arr, volumeNumber):
        print(f"LID: {self.lid} Article Title: {self.title} Article Link: {self.link} DocumentNumber: {self.documentNumber}")
        for paragraph in self.paragraphList:
            paragraph.insertIntoDatabase(self.documentNumber, para_arr, people_men_arr)
        article_arr.append(np.array([self.documentNumber, volumeNumber, self.lid, self.title, self.link]))
        return


#Paragraph class (under Article)
class Paragraph:
    parid = None
    personids = None
    text = None
    sentsList = None
    position = None

    #Constructor for Paragraph
    def __init__(self, text, parid, position):
        self.text = text
        self.parid = parid
        self.sentsList = []
        self.personids = set()
        self.position = position

    #Function to add key sentence to sentsList
    def addSent(self, newSent):
        self.sentsList.append(newSent)

    def gatherPersonIds(self):
        for sent in self.sentsList:
            self.personids.update(sent.pids)

    def getPersonIds(self):
        if self.personids == set():
            self.gatherPersonIds()
        return self.personids


    def insertIntoDatabase(self, artid, para_arr, people_men_arr):
        print(f"personids: {self.getPersonIds()}")
        para_arr.append(np.array([self.parid, artid, self.position, 0, 0, self.text]))
        for pid in self.getPersonIds():
            people_men_arr.append(np.array([self.parid, pid]))
        return
    


#Sentences class (under Articles)
class Sentence:
    text = None
    #List of ID numbers for names that appear in the sentence. Always will be numbers.
    pids = None
    #List of persons in a sentence. Always will be filled with Persons Class.


    #Constructor for Sentence
    def __init__(self, text, pids):
        self.text = text
        self.pids = [int(x) for x in pids]

