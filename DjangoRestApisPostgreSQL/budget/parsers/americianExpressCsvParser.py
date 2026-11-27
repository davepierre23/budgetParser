import sys
import logging
import pyexcel as p
from datetime import datetime
import sys
import pandas as pd
import logging as log
logging.basicConfig(format='%(message)s', level=logging.INFO)
from config import DATA_DIR, MODEL_DATE,  MODEL_AMOUNT,  MODEL_DESCRIPTION,  MODEL_ORIGIN
import os
import filecmp

directory = "/Users/davepierre/Documents/Projects/budgetParser/data"
DATE='Date'
AMOUNT='Amount'
DESCRIPTION = 'Description'


def parse(name):
    # load the Excel sheet into a pandas dataframe
    df =pd.read_csv(name, encoding='unicode_escape')
    df[DATE] = pd.to_datetime(df[DATE])
    #convert the values of the excel sheet 
    df[AMOUNT] = df[AMOUNT].astype(float)
    df = df[df[AMOUNT] > 0]
    df = convertToModels(df)
    
    return df


  
def convertToModels(df):
 
    new_df = df.loc[:, [DATE,DESCRIPTION, AMOUNT]]

    #basic model 
    #Date  #Description #Amount
    new_df.columns = [MODEL_DATE,MODEL_DESCRIPTION, MODEL_AMOUNT]
    new_df[MODEL_ORIGIN] = 'AmericanExpress'

    #  expenses are negatives
    new_df[MODEL_AMOUNT] = new_df[MODEL_AMOUNT] * -1
    return new_df



def downloadFile(fileName="americanExpressStatements/activity.csv"):
        df = pd.read_csv(
        fileName,
        skiprows=1,
        encoding="unicode_escape"
    )
        return df


#must be '%Y-%m-%d' to save in datbase
def convertDate(date="11 Jan 2022"):
    return datetime.datetime.strptime(date.replace(".", ""), '%d %b %Y').strftime('%Y-%m-%d')


# xls is americianEpress
def canParse(full_path):
    return ".csv"  in full_path and "activity" in full_path

def parseByMonth(name=""):
    
    df = parse(name)

    expense_by_month_year = df.groupby([df[MODEL_DATE].dt.year, df[MODEL_DATE].dt.month])[MODEL_AMOUNT].sum()

    # print the aggregated income by month and year
    log.info(expense_by_month_year)

def parseByYear(name=""):
    
    df = parse(name)

   # group the data by month and year, and sum the income
    expense_by_year = df.groupby([df[MODEL_DATE].dt.year])[MODEL_AMOUNT].sum()

    # print the aggregated income by month and year
    log.info(expense_by_year)


def main(name):

    n = len(sys.argv)
    if(n>1):
        fileName = sys.argv[1]
    else:
        fileName = name
    df =parse(name)
    print(df)



if __name__ == "__main__":
     main(DATA_DIR+"/activity.csv")