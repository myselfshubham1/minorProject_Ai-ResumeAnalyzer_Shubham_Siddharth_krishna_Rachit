

import streamlit as st
import sqlite3
import re
import io
from datetime import datetime
import pandas as pd
import plotly.express as px

from pdfminer.high_level import extract_text, extract_pages
from pdfminer.layout import LAParams

DB_NAME     = "resume_analyzer.db"
ADMIN_USER  = "admin"
ADMIN_PASS  = "admin123"
MAX_MB      = 5

 
SKILLS_DB = {
    "Data Science": [
        "python","r","machine learning","deep learning","tensorflow","keras","pytorch",
        "scikit-learn","pandas","numpy","matplotlib","seaborn","sql","statistics",
        "data visualization","nlp","natural language processing","computer vision",
        "spark","hadoop","tableau","power bi","excel","jupyter","data analysis",
        "feature engineering","model deployment","mlflow","xgboost","random forest",
        "neural networks","data mining","big data","hive","kafka","airflow","pyspark",
        "mongodb","time series","reinforcement learning","a/b testing","dbt","looker",
    ],
    "Web Development": [
        "html","css","javascript","react","angular","vue","node.js","nodejs","express",
        "django","flask","php","laravel","bootstrap","tailwind","mysql","postgresql",
        "mongodb","redis","rest api","graphql","typescript","webpack","git","docker",
        "aws","responsive design","jquery","sass","next.js","nextjs","firebase",
        "heroku","vercel","ci/cd","github","gitlab","kubernetes","microservices",
        "oauth","jwt","websockets","three.js","storybook",
    ],
    "Android Development": [
        "android","java","kotlin","android studio","sqlite","firebase","retrofit",
        "okhttp","mvvm","mvp","room database","jetpack","coroutines","rxjava","gradle",
        "material design","google play","rest api","json","unit testing","espresso",
        "dagger","hilt","navigation component","viewmodel","livedata","workmanager",
        "compose","kotlin flows","bluetooth","nfc","google maps api",
    ],
    "iOS Development": [
        "swift","objective-c","xcode","swiftui","uikit","core data","alamofire",
        "cocoapods","spm","mvvm","mvc","combine","rxswift","firebase","arkit",
        "core ml","push notifications","testflight","app store","auto layout",
        "storyboard","unit testing","instruments","keychain","mapkit","cloudkit",
        "spritekit","realitykit","widgets","app clips",
    ],
    "UI/UX Design": [
        "figma","sketch","adobe xd","invision","wireframing","prototyping",
        "user research","usability testing","information architecture","interaction design",
        "visual design","typography","color theory","photoshop","illustrator",
        "after effects","zeplin","marvel","design systems","accessibility","user flows",
        "personas","a/b testing","heuristic evaluation","card sorting","html","css",
        "ux writing","motion design","principle","lottie","framer",
    ],
    "Business Analytics": [
        "excel","sql","tableau","power bi","python","r","statistics","data analysis",
        "business intelligence","kpi","dashboarding","financial modeling","forecasting",
        "market research","google analytics","salesforce","sap","erp","crm",
        "data visualization","reporting","pivot tables","vlookup","regression analysis",
        "hypothesis testing","powerpoint","agile","scrum","jira","confluence",
        "alteryx","qlik","domo","snowflake","google data studio",
    ],
}

ROADMAPS = {
    "Data Science": [
        {"phase":1,"title":"Build the Foundation","duration":"1–2 months","color":"#4f8ef7","icon":"",
         "steps":["Master Python: data types, loops, functions, classes, file I/O",
                  "Learn NumPy for numerical computing and array operations",
                  "Learn Pandas for data manipulation, cleaning, and aggregation",
                  "Study descriptive statistics: mean, variance, distributions, correlation",
                  "Build data visualizations with Matplotlib and Seaborn"],
         "projects":["EDA report on a Kaggle dataset","Data cleaning pipeline for messy CSV data"],
         "resources":[("Python for Everybody","Coursera","https://www.coursera.org/specializations/python"),
                      ("Kaggle Pandas Course","Kaggle","https://www.kaggle.com/learn/pandas"),
                      ("Statistics for Data Science","Udemy","https://www.udemy.com/course/statistics-for-data-science-and-business-analysis/")]},
        {"phase":2,"title":"Core Machine Learning","duration":"2–3 months","color":"#43e97b","icon":"",
         "steps":["Understand supervised vs unsupervised learning paradigms",
                  "Learn scikit-learn: regression, classification, clustering algorithms",
                  "Master model evaluation: accuracy, F1-score, confusion matrix, ROC-AUC",
                  "Study feature engineering, selection, and preprocessing pipelines",
                  "Learn cross-validation and hyperparameter tuning"],
         "projects":["Predict house prices (regression)","Customer churn classification","Customer segmentation with K-Means"],
         "resources":[("Machine Learning by Andrew Ng","Coursera","https://www.coursera.org/learn/machine-learning"),
                      ("Hands-On ML with Scikit-Learn","O'Reilly","https://www.oreilly.com/library/view/hands-on-machine-learning/9781492032632/")]},
        {"phase":3,"title":"Deep Learning & Specialisation","duration":"2–3 months","color":"#f64f59","icon":"",
         "steps":["Learn neural networks, backpropagation, and activation functions",
                  "Build models with TensorFlow/Keras or PyTorch",
                  "Explore CNNs for computer vision and RNNs/Transformers for NLP",
                  "Study model deployment: Flask/FastAPI APIs, Docker, cloud platforms",
                  "Learn MLOps basics: experiment tracking with MLflow, model versioning"],
         "projects":["Image classifier (CNN)","Sentiment analysis model","Deploy an ML model as REST API"],
         "resources":[("Deep Learning Specialization","Coursera","https://www.coursera.org/specializations/deep-learning"),
                      ("PyTorch Official Tutorials","pytorch.org","https://pytorch.org/tutorials/")]},
        {"phase":4,"title":"Portfolio & Job Readiness","duration":"1–2 months","color":"#f6d365","icon":"",
         "steps":["Build 3–4 end-to-end projects and host them on GitHub",
                  "Create a professional portfolio website or Kaggle profile",
                  "Practice SQL: JOINs, window functions, query optimisation",
                  "Prepare for technical interviews: stats, ML theory, coding (LeetCode)",
                  "Network on LinkedIn and attend data science meetups"],
         "projects":["End-to-end ML pipeline on GitHub","Kaggle competition submission","Personal portfolio site"],
         "resources":[("LeetCode","Practice","https://leetcode.com/"),
                      ("Mode SQL Tutorial","Mode","https://mode.com/sql-tutorial/")]},
    ],
    "Web Development": [
        {"phase":1,"title":"HTML, CSS & JavaScript Basics","duration":"1–2 months","color":"#4f8ef7","icon":"",
         "steps":["Learn HTML5 semantic elements, forms, accessibility",
                  "Master CSS: flexbox, grid, responsive design, animations",
                  "JavaScript fundamentals: DOM, events, async/await, ES6+",
                  "Version control with Git and GitHub",
                  "Deploy a static site on Netlify or Vercel"],
         "projects":["Personal portfolio website","Responsive landing page clone"],
         "resources":[("freeCodeCamp Responsive Web Design","freeCodeCamp","https://www.freecodecamp.org/learn/2022/responsive-web-design/"),
                      ("The Odin Project","Free","https://www.theodinproject.com/")]},
        {"phase":2,"title":"Frontend Framework (React)","duration":"2–3 months","color":"#43e97b","icon":"",
         "steps":["Learn React: components, props, state, hooks (useState, useEffect)",
                  "State management with Context API or Redux Toolkit",
                  "React Router for client-side navigation",
                  "Fetch data from REST APIs using Axios/Fetch",
                  "Style with Tailwind CSS or styled-components"],
         "projects":["Weather app (API integration)","Task management app (CRUD)","Movie search app"],
         "resources":[("React — The Complete Guide","Udemy","https://www.udemy.com/course/react-the-complete-guide-incl-redux/"),
                      ("React Official Docs","react.dev","https://react.dev/")]},
        {"phase":3,"title":"Backend & Databases","duration":"2–3 months","color":"#f64f59","icon":"",
         "steps":["Learn Node.js + Express.js for REST API development",
                  "Design relational databases with MySQL/PostgreSQL",
                  "Learn NoSQL with MongoDB",
                  "Authentication: JWT, OAuth, session management",
                  "API security: CORS, rate limiting, input validation"],
         "projects":["Blog REST API with authentication","E-commerce backend","Real-time chat with WebSockets"],
         "resources":[("The Complete Node.js Developer Course","Udemy","https://www.udemy.com/course/the-complete-nodejs-developer-course-2/"),
                      ("MongoDB University","Free","https://learn.mongodb.com/")]},
        {"phase":4,"title":"DevOps, Portfolio & Interviews","duration":"1–2 months","color":"#f6d365","icon":"",
         "steps":["Containerise apps with Docker",
                  "CI/CD pipelines with GitHub Actions",
                  "Deploy to AWS/GCP/Heroku/Vercel",
                  "Build 3 full-stack projects for your portfolio",
                  "Practice DSA for coding interviews on LeetCode"],
         "projects":["Full-stack social app","Real-time collaborative tool","Personal developer blog"],
         "resources":[("Full Stack Open","Uni Helsinki","https://fullstackopen.com/en/"),
                      ("Docker for Developers","Udemy","https://www.udemy.com/course/docker-and-kubernetes-the-complete-guide/")]},
    ],
    "Android Development": [
        {"phase":1,"title":"Java / Kotlin Fundamentals","duration":"1–2 months","color":"#4f8ef7","icon":"☕",
         "steps":["Learn Kotlin syntax, null safety, coroutines",
                  "OOP principles: classes, inheritance, interfaces",
                  "Android Studio IDE layout and Gradle build system",
                  "XML layouts: LinearLayout, ConstraintLayout, RecyclerView",
                  "Activities, Intents, Fragments lifecycle"],
         "projects":["Calculator app","To-do list app"],
         "resources":[("Android Basics in Kotlin","Google","https://developer.android.com/courses/android-basics-kotlin/course"),
                      ("Kotlin Official Docs","kotlinlang.org","https://kotlinlang.org/docs/home.html")]},
        {"phase":2,"title":"Architecture & Jetpack","duration":"2–3 months","color":"#43e97b","icon":"",
         "steps":["MVVM architecture with ViewModel + LiveData/StateFlow",
                  "Room Database for local data persistence",
                  "Jetpack Navigation Component",
                  "Retrofit + OkHttp for network requests",
                  "Dependency injection with Hilt"],
         "projects":["News reader app (API + Room cache)","Weather app with MVVM"],
         "resources":[("Android Jetpack Masterclass","Udemy","https://www.udemy.com/course/android-jetpack-masterclass/")]},
        {"phase":3,"title":"Advanced Topics & Publishing","duration":"2 months","color":"#f64f59","icon":"🚀",
         "steps":["Jetpack Compose for modern UI","Firebase Authentication and Firestore",
                  "WorkManager for background tasks","Testing: JUnit, Espresso",
                  "Publishing to Google Play Store"],
         "projects":["Chat application with Firebase","Expense tracker with Compose"],
         "resources":[("Jetpack Compose","Google","https://developer.android.com/jetpack/compose")]},
    ],
    "iOS Development": [
        {"phase":1,"title":"Swift & Xcode Basics","duration":"1–2 months","color":"#4f8ef7","icon":"",
         "steps":["Swift: variables, functions, optionals, closures, protocols",
                  "UIKit: UIViewController, UITableView, UICollectionView",
                  "Auto Layout and Storyboards/Programmatic UI",
                  "MVC design pattern","Xcode debugging and instruments"],
         "projects":["To-do list app","Weather app with UIKit"],
         "resources":[("iOS App Development Bootcamp","Udemy","https://www.udemy.com/course/ios-13-app-development-bootcamp/"),
                      ("Hacking with Swift","Paul Hudson","https://www.hackingwithswift.com/")]},
        {"phase":2,"title":"SwiftUI & Modern Patterns","duration":"2–3 months","color":"#43e97b","icon":"✨",
         "steps":["SwiftUI: Views, State, Binding, @EnvironmentObject",
                  "Networking with URLSession and Combine/async-await",
                  "Core Data for persistence","MVVM architecture",
                  "Push notifications and background tasks"],
         "projects":["Social feed app (SwiftUI)","Recipe app with Core Data"],
         "resources":[("SwiftUI Masterclass","Udemy","https://www.udemy.com/course/swiftui-masterclass-course-ios-development-with-swift/")]},
    ],
    "UI/UX Design": [
        {"phase":1,"title":"Design Fundamentals","duration":"1–2 months","color":"#4f8ef7","icon":"🎨",
         "steps":["Study colour theory, typography, spacing, and grids",
                  "Learn Gestalt principles and visual hierarchy",
                  "Master Figma: components, auto-layout, variants",
                  "Understand UX research methods: interviews, surveys, usability tests",
                  "Study popular design systems (Material, Apple HIG)"],
         "projects":["Redesign an existing app's UI in Figma","Personal brand identity design"],
         "resources":[("Google UX Design Certificate","Coursera","https://www.coursera.org/professional-certificates/google-ux-design"),
                      ("Figma Essentials","Udemy","https://www.udemy.com/course/figma-ux-ui-design-user-experience-tutorial-course/")]},
        {"phase":2,"title":"UX Process & Prototyping","duration":"2–3 months","color":"#43e97b","icon":"🖌️",
         "steps":["Conduct user research and synthesise insights",
                  "Create user personas, journey maps, and information architecture",
                  "Build low-fi wireframes and high-fi prototypes in Figma",
                  "Run usability tests and iterate on findings",
                  "Document designs with specs and annotations in Zeplin"],
         "projects":["Full UX case study (research → prototype → test)","Mobile app redesign with user research"],
         "resources":[("Interaction Design Foundation","IxDF","https://www.interaction-design.org/courses")]},
    ],
    "Business Analytics": [
        {"phase":1,"title":"Data & Analytics Foundations","duration":"1–2 months","color":"#4f8ef7","icon":"",
         "steps":["Master Excel: PivotTables, VLOOKUP, power query, charts",
                  "Learn SQL: SELECT, JOIN, GROUP BY, window functions",
                  "Understand business KPIs and metrics frameworks",
                  "Study descriptive statistics and probability basics",
                  "Learn data storytelling and presentation skills"],
         "projects":["Sales dashboard in Excel","SQL analysis of a public dataset"],
         "resources":[("Excel Skills for Business","Coursera","https://www.coursera.org/specializations/excel"),
                      ("Mode SQL Tutorial","Mode","https://mode.com/sql-tutorial/")]},
        {"phase":2,"title":"BI Tools & Advanced Analytics","duration":"2–3 months","color":"#43e97b","icon":"",
         "steps":["Build interactive dashboards in Tableau or Power BI",
                  "Learn Python/R for data analysis and automation",
                  "Study predictive analytics: regression, forecasting",
                  "Understand A/B testing and statistical significance",
                  "Learn Google Analytics and web analytics fundamentals"],
         "projects":["Executive dashboard in Tableau/Power BI","Customer segmentation analysis","Marketing funnel analysis"],
         "resources":[("Tableau Training","Udemy","https://www.udemy.com/course/tableau10/"),
                      ("Google Data Analytics Certificate","Coursera","https://www.coursera.org/professional-certificates/google-data-analytics")]},
    ],
}

COURSES = {
    "Data Science":[
        ("Machine Learning by Andrew Ng","Coursera","https://www.coursera.org/learn/machine-learning"),
        ("Python for Data Science & ML Bootcamp","Udemy","https://www.udemy.com/course/python-for-data-science-and-machine-learning-bootcamp/"),
        ("Deep Learning Specialization","Coursera","https://www.coursera.org/specializations/deep-learning"),
        ("IBM Data Science Professional Cert","Coursera","https://www.coursera.org/professional-certificates/ibm-data-science"),
        ("SQL for Data Analysis","LinkedIn Learning","https://www.linkedin.com/learning/sql-for-data-analysis"),
    ],
    "Web Development":[
        ("The Web Developer Bootcamp","Udemy","https://www.udemy.com/course/the-web-developer-bootcamp/"),
        ("Full Stack Open","Uni Helsinki","https://fullstackopen.com/en/"),
        ("React — The Complete Guide","Udemy","https://www.udemy.com/course/react-the-complete-guide-incl-redux/"),
        ("Node.js Developer Course","Udemy","https://www.udemy.com/course/the-complete-nodejs-developer-course-2/"),
        ("CS50 Web Programming","Harvard/edX","https://cs50.harvard.edu/web/2020/"),
    ],
    "Android Development":[
        ("Android Basics in Kotlin","Google","https://developer.android.com/courses/android-basics-kotlin/course"),
        ("Android Jetpack Masterclass","Udemy","https://www.udemy.com/course/android-jetpack-masterclass/"),
        ("Complete Android Developer Course","Udemy","https://www.udemy.com/course/the-complete-android-oreo-developer-course/"),
    ],
    "iOS Development":[
        ("iOS & Swift Bootcamp","Udemy","https://www.udemy.com/course/ios-13-app-development-bootcamp/"),
        ("SwiftUI Masterclass","Udemy","https://www.udemy.com/course/swiftui-masterclass-course-ios-development-with-swift/"),
        ("Hacking with Swift","Paul Hudson","https://www.hackingwithswift.com/"),
    ],
    "UI/UX Design":[
        ("Google UX Design Certificate","Coursera","https://www.coursera.org/professional-certificates/google-ux-design"),
        ("Figma UI/UX Essentials","Udemy","https://www.udemy.com/course/figma-ux-ui-design-user-experience-tutorial-course/"),
        ("Interaction Design Foundation","IxDF","https://www.interaction-design.org/courses"),
    ],
    "Business Analytics":[
        ("Business Analytics Specialization","Coursera","https://www.coursera.org/specializations/business-analytics"),
        ("Power BI Desktop for BI","Udemy","https://www.udemy.com/course/microsoft-power-bi-up-running-with-power-bi-desktop/"),
        ("Google Data Analytics Certificate","Coursera","https://www.coursera.org/professional-certificates/google-data-analytics"),
    ],
}

TIPS = {
    "Fresher":[
        " Lead with **projects & certifications** to compensate for limited formal experience",
        " Include your **CGPA/GPA** if 7.0+ — it signals academic strength to screeners",
        " List **every relevant tech and tool** you've used, even from coursework or hobby projects",
        " Write a strong **3-line objective summary** highlighting your target role and key skills",
        " Add **hackathons, open-source contributions** — they strongly differentiate you",
    ],
    "Intermediate":[
        " **Quantify achievements** — replace 'improved performance' with 'reduced load time by 40%'",
        " Be specific per role: list **exact tech stack** used in each position",
        "Highlight any **leadership or mentoring** roles, even informal ones",
        " **Recent certifications** signal continuous learning — add them prominently",
        "🔍 **Tailor skills section** to each JD — match the recruiter's exact keywords",
    ],
    "Experienced":[
        " Put **leadership and business impact** at the top — team sizes, budgets, outcomes",
        " Use **impact metrics**: scale, uptime %, cost savings, revenue influenced",
        " Showcase **2–3 flagship projects** with problem → solution → result narrative",
        " List **publications, patents, conference talks** — they add instant credibility",
        " Highlight **cross-functional work** — show you collaborate across engineering, product & business",
    ],
}


def init_db():
    conn = sqlite3.connect(DB_NAME); c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS user_data (
        ID INTEGER PRIMARY KEY AUTOINCREMENT, Name TEXT, Email_ID TEXT,
        resume_score INTEGER, Timestamp TEXT, Page_no INTEGER,
        Predicted_Field TEXT, User_level TEXT, Actual_skills TEXT,
        Recommended_skills TEXT, Recommended_courses TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS user_feedback (
        ID INTEGER PRIMARY KEY AUTOINCREMENT, feed_name TEXT,
        feed_email TEXT, feed_score INTEGER, comments TEXT, Timestamp TEXT)""")
    conn.commit(); conn.close()

def insert_user(name,email,score,pages,field,level,actual,rec_s,rec_c):
    conn=sqlite3.connect(DB_NAME);c=conn.cursor()
    c.execute("""INSERT INTO user_data(Name,Email_ID,resume_score,Timestamp,Page_no,
        Predicted_Field,User_level,Actual_skills,Recommended_skills,Recommended_courses)
        VALUES(?,?,?,?,?,?,?,?,?,?)""",
        (name,email,score,datetime.now().strftime("%Y-%m-%d %H:%M:%S"),pages,field,level,
         ", ".join(actual),", ".join(rec_s),", ".join(t for t,_,_ in rec_c)))
    conn.commit();conn.close()

def insert_fb(name,email,score,comments):
    conn=sqlite3.connect(DB_NAME);c=conn.cursor()
    c.execute("INSERT INTO user_feedback(feed_name,feed_email,feed_score,comments,Timestamp) VALUES(?,?,?,?,?)",
              (name,email,score,comments,datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit();conn.close()

def get_users():
    conn=sqlite3.connect(DB_NAME);df=pd.read_sql_query("SELECT * FROM user_data",conn);conn.close();return df

def get_feedback():
    conn=sqlite3.connect(DB_NAME);df=pd.read_sql_query("SELECT * FROM user_feedback",conn);conn.close();return df

def pdf_text(b):
    try: return extract_text(io.BytesIO(b),laparams=LAParams())
    except: return ""

def pdf_pages(b):
    try: return sum(1 for _ in extract_pages(io.BytesIO(b)))
    except: return 1

def find_email(t):
    m=re.search(r'\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b',t)
    return m.group() if m else "Not found"

def find_phone(t):
    m=re.search(r'[\+\(]?[1-9][0-9 .\-\(\)]{8,}[0-9]',t)
    return m.group().strip() if m else "Not found"

def find_name(t):
    for line in t.split('\n')[:10]:
        line=line.strip()
        if 2<=len(line.split())<=4 and re.match(r'^[A-Za-z][\w\s\.\-]+$',line):
            if ' ' in line and not re.search(r'\d',line): return line
    cl=[l.strip() for l in t.split('\n') if l.strip()]
    return cl[0] if cl else "Not found"

def find_skills(text,pool):
    tl=text.lower();found=set()
    for sk in pool:
        s=sk.lower()
        if len(s)<=3:
            if re.search(r'\b'+re.escape(s)+r'\b',tl): found.add(sk)
        elif s in tl: found.add(sk)
    return sorted({s.title() for s in found})

def find_exp(t):
    tl=t.lower()
    for p in [r'(\d+)\+?\s*years?\s+of\s+experience',r'(\d+)\+?\s*years?\s+experience',
              r'experience\s*[:\-]?\s*(\d+)\+?\s*years?',r'(\d+)\+?\s*yrs?\s+exp']:
        m=re.search(p,tl)
        if m: return int(m.group(1))
    if any(k in tl for k in ['fresher','fresh graduate','entry level','recent graduate']): return 0
    return None

def find_sections(t):
    tl=t.lower()
    return {
        'Objective/Summary': any(k in tl for k in ['objective','summary','profile','about me','career goal']),
        'Education':         any(k in tl for k in ['education','qualification','university','college','degree','b.tech','bachelor','master','mba','bsc','msc']),
        'Experience':        any(k in tl for k in ['experience','employment','internship','intern','worked at','work history']),
        'Skills':            any(k in tl for k in ['skill','technical','proficiency','expertise','technologies']),
        'Achievements':      any(k in tl for k in ['achievement','award','honor','accomplishment','recognition']),
        'Projects':          any(k in tl for k in ['project','portfolio','built','developed','created']),
        'Certifications':    any(k in tl for k in ['certification','certificate','certified','credential']),
        'Hobbies/Interests': any(k in tl for k in ['hobby','hobbies','interest','activities','passion']),
    }

def predict_role(skills):
    sl={s.lower() for s in skills};best_r,best_s="General",0.0
    for role,sk_list in SKILLS_DB.items():
        ov=len(sl&set(sk_list));sc=ov/len(sk_list)
        if sc>best_s: best_s,best_r=sc,role
    return best_r

def miss_skills(found,role,n=12):
    fl={s.lower() for s in found}
    return [s.title() for s in SKILLS_DB.get(role,[]) if s.lower() not in fl][:n]

def score_resume(sections,skills,role,exp):
    bd={}
    mand=['Objective/Summary','Education','Experience','Skills','Achievements']
    pres=sum(1 for s in mand if sections.get(s,False))
    ss=round((pres/len(mand))*40)
    bd['Section Completeness']=(ss,40,f"{pres}/{len(mand)} mandatory sections")
    if role in SKILLS_DB:
        rs=set(SKILLS_DB[role]);fl={s.lower() for s in skills}
        ov=len(fl&rs);ks=min(30,round((ov/max(len(rs),1))*120))
    else: ks=min(len(skills)*2,30)
    ks=max(ks,2 if skills else 0)
    bd['Keyword Relevance']=(ks,30,f"{len(skills)} skills matched")
    opt=['Projects','Certifications','Hobbies/Interests']
    op=sum(1 for s in opt if sections.get(s,False))
    os_=round((op/len(opt))*20)
    bd['Optional Sections']=(os_,20,f"{op}/{len(opt)} optional sections")
    if exp is None:    es,en=5,"Not explicitly stated"
    elif exp==0:       es,en=3,"Fresher"
    elif exp<=2:       es,en=7,f"{exp} year(s)"
    else:              es,en=10,f"{exp}+ years"
    bd['Experience']=(es,10,en)
    return min(ss+ks+os_+es,100),bd

def ulevel(exp):
    if exp is None or exp<=1: return "Fresher"
    if exp<=3: return "Intermediate"
    return "Experienced"


def jd_role(text):
    tl=text.lower()
    kw={
        "Data Science":["data scientist","machine learning","data analyst","ml engineer","data engineer","nlp","deep learning","ai engineer"],
        "Web Development":["web developer","frontend","front-end","backend","back-end","full stack","fullstack","react developer","node developer","software engineer","django","flask developer"],
        "Android Development":["android developer","android engineer","mobile developer","kotlin developer","java android"],
        "iOS Development":["ios developer","swift developer","mobile developer","swiftui"],
        "UI/UX Design":["ui designer","ux designer","ui/ux","product designer","interaction designer","visual designer"],
        "Business Analytics":["business analyst","data analyst","bi developer","business intelligence","product analyst","analytics engineer"],
    }
    best_r,best_c="General",0
    for role,words in kw.items():
        cnt=sum(1 for k in words if k in tl)
        if cnt>best_c: best_c,best_r=cnt,role
    return best_r

def jd_experience(text):
    tl=text.lower()
    for p in [r'(\d+)\+?\s*[\-–]?\s*(\d+)?\s*years?\s+of\s+experience',
              r'(\d+)\+?\s*years?\s+(?:of\s+)?(?:relevant\s+)?experience',
              r'minimum\s+(\d+)\+?\s*years?',r'at\s+least\s+(\d+)\+?\s*years?']:
        m=re.search(p,tl)
        if m: return m.group(0).capitalize()
    for k,v in [('senior','5+ years'),('junior','0–2 years'),('mid-level','2–4 years'),
                ('lead','6+ years'),('principal','8+ years'),('entry level','0–1 year')]:
        if k in tl: return v
    return "Not specified"

def jd_education(text):
    tl=text.lower()
    for deg in ["ph.d","phd","master's","masters","m.tech","mba","msc",
                "bachelor's","bachelors","b.tech","b.e.","bsc","degree in"]:
        if deg in tl:
            idx=tl.find(deg)
            return text[max(0,idx-5):idx+60].strip().replace('\n',' ')[:80]
    return "Not specified"

def jd_responsibilities(text):
    lines=text.split('\n');resp=[]
    verbs=['develop','design','build','create','implement','manage','lead','analyse','analyze',
           'maintain','deploy','optimise','optimize','collaborate','write','test','review',
           'architect','mentor','deliver','drive','own','support','define','own','own','scale']
    for line in lines:
        line=line.strip()
        if len(line)>20:
            ll=line.lower().lstrip('•-–* ')
            if any(ll.startswith(v) for v in verbs): resp.append(line.lstrip('•-–* '))
    return resp[:8]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:ital,wght@0,300;0,400;0,500;0,600;1,400&display=swap');

html,body,[data-testid="stApp"]{background:#080b14!important;font-family:'DM Sans',sans-serif;color:#e2e8f0}
#MainMenu,footer,header{visibility:hidden}
[data-testid="stDeployButton"]{display:none}
.block-container{padding-top:1.5rem!important;max-width:1120px}

/* ── SIDEBAR ── */
[data-testid="stSidebar"]{background:#060810!important;border-right:1px solid #161a2e}
[data-testid="stSidebar"] .stRadio>div{gap:2px!important}
[data-testid="stSidebar"] .stRadio label{
  display:flex;align-items:center;padding:11px 18px;border-radius:10px;
  cursor:pointer;transition:all .18s;color:#4b5563!important;
  font-size:.91rem;font-family:'DM Sans',sans-serif;font-weight:500;margin:1px 4px}
[data-testid="stSidebar"] .stRadio label:hover{background:#101627;color:#cbd5e1!important}

/* ── CARDS ── */
.card{background:#0d1121;border:1px solid #161a2e;border-radius:16px;padding:22px;margin-bottom:14px}
.card:hover{border-color:#1e2640}
.card-blue{border-left:3px solid #3b82f6}

/* ── STAT BOXES ── */
.stat-box{background:#0d1121;border:1px solid #161a2e;border-radius:12px;padding:16px;text-align:center}
.stat-num{font-family:'Syne',sans-serif;font-size:2rem;font-weight:700;color:#60a5fa;line-height:1.1}
.stat-lbl{font-size:.75rem;color:#374151;margin-top:3px;font-weight:500}

/* ── SCORE ── */
.score-green{color:#4ade80}.score-amber{color:#fbbf24}.score-red{color:#f87171}

/* ── TAGS ── */
.skill-tag{display:inline-block;background:#0c1f3d;border:1px solid #1d4ed8;color:#93c5fd;
  padding:5px 12px;border-radius:20px;margin:3px;font-size:.79rem;font-weight:500}
.rec-tag{display:inline-block;background:#1c1400;border:1px solid #92400e;color:#fcd34d;
  padding:5px 12px;border-radius:20px;margin:3px;font-size:.79rem;font-weight:500}
.jd-tag{display:inline-block;background:#0f1f1a;border:1px solid #064e3b;color:#6ee7b7;
  padding:5px 12px;border-radius:20px;margin:3px;font-size:.79rem;font-weight:500}

/* ── SECTION BADGES ── */
.sbadge-ok{display:inline-flex;align-items:center;gap:6px;background:#0a1f12;
  border:1px solid #14532d;color:#4ade80;padding:6px 12px;border-radius:8px;font-size:.8rem;font-weight:500;margin:4px}
.sbadge-no{display:inline-flex;align-items:center;gap:6px;background:#160a0a;
  border:1px solid #3f1a1a;color:#f87171;padding:6px 12px;border-radius:8px;font-size:.8rem;font-weight:500;margin:4px}

/* ── PHASE CARD ── */
.phase-card{background:#0c0e1e;border:1px solid #161a2e;border-radius:14px;padding:20px 22px;margin-bottom:12px}

/* ── REQ BOX ── */
.req-box{background:#0b1428;border:1px solid #1e3a5f;border-radius:12px;padding:14px 18px;margin-bottom:10px}
.req-label{font-size:.7rem;font-weight:600;text-transform:uppercase;letter-spacing:1px;color:#3b82f6;margin-bottom:5px}

/* ── PAGE HEADER ── */
.pg-h{font-family:'Syne',sans-serif;font-size:2rem;font-weight:800;color:#f1f5f9;margin-bottom:2px}
.pg-s{font-size:.9rem;color:#374151;margin-bottom:18px}

/* ── INPUTS ── */
[data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea{
  background:#0d1121!important;border:1px solid #1e2235!important;
  color:#e2e8f0!important;border-radius:10px!important}
[data-testid="stFileUploader"]{background:#0a0d1a!important;border:2px dashed #1a2440!important;border-radius:14px!important}

/* ── BUTTONS ── */
.stButton>button{
  background:linear-gradient(135deg,#2563eb,#7c3aed)!important;
  border:none!important;color:white!important;font-weight:600!important;
  border-radius:10px!important;padding:10px 24px!important;font-family:'DM Sans',sans-serif!important}
.stButton>button:hover{opacity:.85!important}

/* ── PROGRESS ── */
[data-testid="stProgress"]>div>div{background:linear-gradient(90deg,#3b82f6,#8b5cf6)!important;border-radius:4px!important}
[data-testid="stProgress"]>div{background:#161a2e!important;border-radius:4px!important}

/* ── EXPANDER ── */
[data-testid="stExpander"]{background:#0d1121!important;border:1px solid #161a2e!important;border-radius:12px!important}
[data-testid="stExpander"] summary{color:#e2e8f0!important}

/* ── DIVIDER ── */
hr{border-color:#161a2e!important;margin:18px 0!important}

/* ── METRICS ── */
[data-testid="stMetric"]{background:#0d1121;border:1px solid #161a2e;border-radius:12px;padding:14px!important}
[data-testid="stMetricValue"]{color:#60a5fa!important;font-family:'Syne',sans-serif}
[data-testid="stMetricLabel"]{color:#374151!important}

/* ── DATAFRAME ── */
[data-testid="stDataFrame"]{border-radius:12px!important;overflow:hidden}
</style>
"""

def tags(items,cls): return " ".join(f'<span class="{cls}">{i}</span>' for i in items)

def score_cls(s): return "score-green" if s>=70 else "score-amber" if s>=40 else "score-red"
def score_hex(s): return "#4ade80" if s>=70 else "#fbbf24" if s>=40 else "#f87171"
def score_lbl(s): return ("Excellent!","#4ade80") if s>=70 else (("Room to improve","#fbbf24") if s>=40 else ("Needs work","#f87171"))

def h_bar(pct,color,height=6):
    return f'<div style="background:#161a2e;border-radius:4px;height:{height}px"><div style="width:{int(pct*100)}%;background:{color};height:{height}px;border-radius:4px"></div></div>'

def section_header(title,subtitle=""):
    st.markdown(f'<div style="font-family:Syne,sans-serif;font-size:1.05rem;font-weight:700;color:#e2e8f0;margin-bottom:{"4px" if subtitle else "12px"}">{title}</div>',unsafe_allow_html=True)
    if subtitle: st.markdown(f'<div style="font-size:.8rem;color:#374151;margin-bottom:12px">{subtitle}</div>',unsafe_allow_html=True)

CHART_STYLE=dict(plot_bgcolor='rgba(0,0,0,0)',paper_bgcolor='rgba(0,0,0,0)',
                 font_color='#64748b',title_font_family='Syne',
                 title_font_color='#e2e8f0',margin=dict(t=40,b=20,l=10,r=10))

def phase_card(ph):
    color=ph['color']
    steps_h="".join(f'<div style="display:flex;gap:9px;align-items:flex-start;margin:7px 0"><div style="width:6px;height:6px;border-radius:50%;background:{color};margin-top:7px;flex-shrink:0"></div><span style="color:#94a3b8;font-size:.86rem">{s}</span></div>' for s in ph['steps'])
    proj_h ="".join(f'<div style="color:#e2e8f0;font-size:.82rem;margin:4px 0">🏗️ {p}</div>' for p in ph.get('projects',[]))
    res_h  ="".join(f'<div style="margin:4px 0;font-size:.82rem">📚 <a href="{u}" target="_blank" style="color:{color};text-decoration:none">{t}</a> <span style="color:#374151">— {pl}</span></div>' for t,pl,u in ph.get('resources',[]))
    st.markdown(f"""
    <div class="phase-card">
      <div style="display:flex;align-items:center;gap:10px;margin-bottom:14px;flex-wrap:wrap">
        <div style="background:{color}22;border:1px solid {color}55;color:{color};font-family:Syne,sans-serif;font-weight:700;padding:3px 11px;border-radius:6px;font-size:.78rem">PHASE {ph['phase']}</div>
        <div style="font-family:Syne,sans-serif;font-weight:700;color:{color};font-size:1.05rem">{ph['icon']} {ph['title']}</div>
        <div style="margin-left:auto;color:#374151;font-size:.79rem">⏱ {ph['duration']}</div>
      </div>
      {steps_h}
      {"<div style='margin:10px 0 4px;color:#374151;font-size:.72rem;font-weight:600;text-transform:uppercase;letter-spacing:1px'>Projects to Build</div>"+proj_h if proj_h else ""}
      {"<div style='margin:10px 0 4px;color:#374151;font-size:.72rem;font-weight:600;text-transform:uppercase;letter-spacing:1px'>Resources</div>"+res_h if res_h else ""}
    </div>""",unsafe_allow_html=True)

def render_sidebar():
    with st.sidebar:
        st.markdown("""
        <div style="padding:22px 18px 10px">
          <div style="font-family:Syne,sans-serif;font-size:1.35rem;font-weight:800;
                      background:linear-gradient(135deg,#60a5fa,#a78bfa);
                      -webkit-background-clip:text;-webkit-text-fill-color:transparent">
             ResumeAI
          </div>
          <div style="font-size:.7rem;color:#1f2937;margin-top:1px">Professional Resume Analyzer</div>
        </div>
        <hr style="border-color:#161a2e;margin:8px 0 14px">
        """,unsafe_allow_html=True)

        page=st.radio("nav",["  Resume Analyzer","🔍  JD Analyzer","User panel"],label_visibility="collapsed")

        st.markdown("<hr style='border-color:#161a2e;margin:14px 0'>",unsafe_allow_html=True)

        try:
            df=get_users(); count=len(df); avg=int(df['resume_score'].mean()) if count else 0
        except: count,avg=0,0

        st.markdown(f"""
        <div style="padding:0 6px">
          <div style="font-size:.68rem;color:#1f2937;font-weight:600;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px">Live Stats</div>
          <div style="display:flex;gap:8px">
            <div class="stat-box" style="flex:1"><div class="stat-num">{count}</div><div class="stat-lbl">Resumes</div></div>
            <div class="stat-box" style="flex:1"><div class="stat-num">{avg}</div><div class="stat-lbl">Avg Score</div></div>
          </div>
        </div>
        """,unsafe_allow_html=True)

        st.markdown("""
        <hr style="border-color:#161a2e;margin:14px 0">
        <div style="padding:0 6px">
          <div style="font-size:.68rem;color:#1f2937;font-weight:600;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px">Supported Roles</div>
          <div style="font-size:.78rem;color:#374151;line-height:1.9">
             Data Science<br> Web Development<br>📱 Android Dev<br> iOS Dev<br> UI/UX Design<br> Business Analytics
          </div>
        </div>
        """,unsafe_allow_html=True)

        st.markdown("""
        <div style="position:fixed;bottom:18px;left:16px;right:16px;font-size:.68rem;color:#111827;text-align:center">
          v2.0 · Built with Streamlit & Python
        </div>""",unsafe_allow_html=True)
    return page

def page_resume():
    st.markdown('<div class="pg-h"> Resume Analyzer</div>',unsafe_allow_html=True)
    st.markdown('<div class="pg-s">Upload your PDF resume — get an instant AI-powered evaluation and skill roadmap</div>',unsafe_allow_html=True)

    uploaded=st.file_uploader("",type=["pdf"],label_visibility="collapsed")

    if not uploaded:
        st.markdown("""
        <div style="background:#0a0d1a;border:2px dashed #1a2440;border-radius:16px;padding:44px;text-align:center;margin-top:8px">
          <div style="font-size:3.5rem;margin-bottom:14px"></div>
          <div style="font-family:Syne,sans-serif;font-size:1.15rem;font-weight:700;color:#e2e8f0;margin-bottom:8px">Drop your resume above to get started</div>
          <div style="color:#374151;font-size:.87rem;margin-bottom:22px">PDF format only · Max 5 MB · Text-based (not scanned image)</div>
          <div style="display:flex;justify-content:center;gap:10px;flex-wrap:wrap">
            <span style="background:#0d1121;border:1px solid #161a2e;color:#60a5fa;padding:6px 14px;border-radius:8px;font-size:.79rem"> Role Prediction</span>
            <span style="background:#0d1121;border:1px solid #161a2e;color:#a78bfa;padding:6px 14px;border-radius:8px;font-size:.79rem"> Score Breakdown</span>
            <span style="background:#0d1121;border:1px solid #161a2e;color:#4ade80;padding:6px 14px;border-radius:8px;font-size:.79rem"> Skill Gap</span>
            <span style="background:#0d1121;border:1px solid #161a2e;color:#fbbf24;padding:6px 14px;border-radius:8px;font-size:.79rem"> Courses</span>
          </div>
        </div>
        """,unsafe_allow_html=True)
        return

    if uploaded.size>MAX_MB*1024*1024:
        st.error(f"File too large ({uploaded.size/1_048_576:.1f} MB). Max: {MAX_MB} MB."); return

    pdf_bytes=uploaded.read()
    with st.spinner("Analysing resume…"):
        text=pdf_text(pdf_bytes); n_pages=pdf_pages(pdf_bytes)

    if not text.strip():
        st.error("Cannot extract text. Use a text-based (not scanned) PDF."); return

    name=find_name(text); email=find_email(text); phone=find_phone(text)
    sections=find_sections(text); exp=find_exp(text); level=ulevel(exp)
    all_pool=list({s for sl in SKILLS_DB.values() for s in sl})
    skills=find_skills(text,all_pool); role=predict_role(skills)
    miss=miss_skills(skills,role); score,bd=score_resume(sections,skills,role,exp)
    courses=COURSES.get(role,COURSES["Data Science"])

    st.success("✅  Analysis complete!")

    #  Profile 
    st.markdown("<hr>",unsafe_allow_html=True)
    section_header("👤 Candidate Profile")
    c1,c2,c3,c4=st.columns(4)
    for col,lbl,val in [(c1,"Name",name),(c2,"Email",email),(c3,"Phone",phone),(c4,"Pages",str(n_pages))]:
        col.markdown(f'<div class="stat-box"><div style="font-size:.68rem;color:#374151;font-weight:600;text-transform:uppercase;letter-spacing:1px;margin-bottom:5px">{lbl}</div><div style="color:#e2e8f0;font-weight:500;font-size:.9rem;word-break:break-all">{val}</div></div>',unsafe_allow_html=True)
    c5,c6=st.columns(2)
    c5.markdown(f'<div class="stat-box" style="margin-top:8px"><div style="font-size:.68rem;color:#374151;font-weight:600;text-transform:uppercase;letter-spacing:1px;margin-bottom:5px">Predicted Role</div><div style="color:#60a5fa;font-weight:700;font-size:1rem">{role}</div></div>',unsafe_allow_html=True)
    c6.markdown(f'<div class="stat-box" style="margin-top:8px"><div style="font-size:.68rem;color:#374151;font-weight:600;text-transform:uppercase;letter-spacing:1px;margin-bottom:5px">Experience Level</div><div style="color:#a78bfa;font-weight:700;font-size:1rem">{level}</div></div>',unsafe_allow_html=True)

    #  Score 
    st.markdown("<hr>",unsafe_allow_html=True)
    section_header("Resume Score")
    cs,cb=st.columns([1,2])
    lbl_text,lbl_col=score_lbl(score)
    with cs:
        st.markdown(f"""
        <div class="card" style="text-align:center;padding:30px 16px">
          <div style="font-family:Syne,sans-serif;font-size:5rem;font-weight:800;line-height:1;{f'color:#4ade80' if score>=70 else f'color:#fbbf24' if score>=40 else 'color:#f87171'}">{score}</div>
          <div style="color:#374151;font-size:.9rem;margin:2px 0">out of 100</div>
          <div style="font-size:.86rem;font-weight:600;color:{lbl_col};margin-top:8px">{lbl_text}</div>
          {h_bar(score/100,score_hex(score),8)}
        </div>""",unsafe_allow_html=True)
    with cb:
        st.markdown('<div class="card" style="padding-bottom:14px">',unsafe_allow_html=True)
        for comp,(earned,total,note) in bd.items():
            pct=earned/total if total else 0
            hx="#4ade80" if pct>=.7 else "#fbbf24" if pct>=.4 else "#f87171"
            st.markdown(f"""
            <div style="margin-bottom:16px">
              <div style="display:flex;justify-content:space-between;margin-bottom:5px">
                <span style="font-size:.84rem;font-weight:500;color:#e2e8f0">{comp}</span>
                <span style="font-size:.84rem;font-weight:700;color:{hx}">{earned}/{total}</span>
              </div>
              {h_bar(pct,hx)}
              <div style="font-size:.73rem;color:#374151;margin-top:4px">{note}</div>
            </div>""",unsafe_allow_html=True)
        st.markdown('</div>',unsafe_allow_html=True)

    #  Sections 
    st.markdown("<hr>",unsafe_allow_html=True)
    section_header("📋 Sections Detected")
    ICONS={'Objective/Summary':'','Education':'','Experience':'','Skills':'',
           'Achievements':'','Projects':'','Certifications':'','Hobbies/Interests':'🎨'}
    badges="".join(f'<span class="sbadge-{"ok" if v else "no"}">{"✓" if v else "✗"} {ICONS.get(s,"📌")} {s}</span>' for s,v in sections.items())
    st.markdown(f'<div style="line-height:2.2">{badges}</div>',unsafe_allow_html=True)

    #  Skills 
    st.markdown("<hr>",unsafe_allow_html=True)
    sc1,sc2=st.columns(2)
    with sc1:
        section_header(f" Skills Found ({len(skills)})")
        st.markdown(f'<div style="line-height:2.3">{tags(skills,"skill-tag")}</div>' if skills else '<div style="color:#374151;font-size:.87rem">No skills detected — add a Skills section.</div>',unsafe_allow_html=True)
    with sc2:
        section_header(f"💡 Skills to Add ({len(miss)})")
        st.markdown(f'<div style="line-height:2.3">{tags(miss,"rec-tag")}</div>' if miss else '<div style="color:#4ade80;font-size:.87rem">Great coverage for your predicted role!</div>',unsafe_allow_html=True)

    #  Courses 
    st.markdown("<hr>",unsafe_allow_html=True)
    with st.expander("  Recommended Courses",expanded=False):
        for i,(title,plat,link) in enumerate(courses,1):
            st.markdown(f'<div style="display:flex;align-items:center;gap:12px;padding:10px 0;border-bottom:1px solid #161a2e"><div style="background:#0c1f3d;color:#3b82f6;font-weight:700;font-family:Syne,sans-serif;width:26px;height:26px;border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:.78rem;flex-shrink:0">{i}</div><div><a href="{link}" target="_blank" style="color:#60a5fa;text-decoration:none;font-weight:500">{title}</a><div style="font-size:.74rem;color:#374151">{plat}</div></div></div>',unsafe_allow_html=True)

    #  Tips 
    st.markdown("<hr>",unsafe_allow_html=True)
    section_header(" Resume Tips",f"Tailored for {level} level")
    for tip in TIPS.get(level,TIPS["Fresher"]):
        st.markdown(f'<div style="background:#0c0e1e;border:1px solid #161a2e;border-left:3px solid #3b82f6;border-radius:8px;padding:10px 14px;margin-bottom:8px;font-size:.86rem;color:#94a3b8">{tip}</div>',unsafe_allow_html=True)

    insert_user(name,email,score,n_pages,role,level,skills,miss,courses)

    #  Feedback 
    st.markdown("<hr>",unsafe_allow_html=True)
    section_header(" Rate This Analysis")
    with st.form("fb"):
        f1,f2=st.columns(2)
        with f1:
            fn=st.text_input("Your Name",value=name if name!="Not found" else "")
            fe=st.text_input("Your Email",value=email if email!="Not found" else "")
        with f2:
            fr=st.select_slider("Rating",options=["⭐","⭐⭐","⭐⭐⭐","⭐⭐⭐⭐","⭐⭐⭐⭐⭐"],value="⭐⭐⭐⭐")
            fc=st.text_area("Comments (optional)",height=68)
        if st.form_submit_button("Submit Feedback ✓",use_container_width=True):
            if fn.strip(): insert_fb(fn,fe,len(fr),fc); st.success("Thanks for your feedback! ")
            else: st.warning("Please enter your name.")

def page_jd():
    st.markdown('<div class="pg-h"> Job Description Analyzer</div>',unsafe_allow_html=True)
    st.markdown('<div class="pg-s">Paste any job description — get skill requirements, gap analysis, and a step-by-step learning roadmap</div>',unsafe_allow_html=True)

    jd=st.text_area("",height=200,placeholder="Paste the full job description here…\n\nExample: We are looking for a Senior Data Scientist with 4+ years of experience in Python, machine learning, and SQL. The candidate should have hands-on experience with TensorFlow or PyTorch and be comfortable deploying models to production using Docker and AWS…",label_visibility="collapsed")

    btn_col,_=st.columns([1,4])
    clicked=btn_col.button("  Analyse JD",use_container_width=True)

    if not clicked or not jd.strip():
        if not jd.strip():
            st.markdown("""
            <div style="background:#0a0d1a;border:1px solid #161a2e;border-radius:14px;padding:26px 28px;margin-top:10px">
              <div style="font-family:Syne,sans-serif;font-weight:700;color:#e2e8f0;font-size:1rem;margin-bottom:14px"> What this tool does</div>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">
                <div style="background:#080b14;border:1px solid #161a2e;border-radius:10px;padding:14px"><div style="color:#60a5fa;font-weight:600;margin-bottom:4px"> Requirement Extraction</div><div style="color:#374151;font-size:.83rem">Pulls out required skills, experience level, and education from any JD</div></div>
                <div style="background:#080b14;border:1px solid #161a2e;border-radius:10px;padding:14px"><div style="color:#a78bfa;font-weight:600;margin-bottom:4px"> Learning Roadmap</div><div style="color:#374151;font-size:.83rem">Phased step-by-step guide to becoming job-ready with timelines</div></div>
                <div style="background:#080b14;border:1px solid #161a2e;border-radius:10px;padding:14px"><div style="color:#4ade80;font-weight:600;margin-bottom:4px">🏗️ Project Ideas</div><div style="color:#374151;font-size:.83rem">Portfolio projects that prove you have the skills for this specific role</div></div>
                <div style="background:#080b14;border:1px solid #161a2e;border-radius:10px;padding:14px"><div style="color:#fbbf24;font-weight:600;margin-bottom:4px"> Interview Tips</div><div style="color:#374151;font-size:.83rem">Targeted preparation advice for each stage of the hiring process</div></div>
              </div>
            </div>""",unsafe_allow_html=True)
        return

    with st.spinner("Parsing job description…"):
        role=jd_role(jd); skills=find_skills(jd,list({s for sl in SKILLS_DB.values() for s in sl}))
        exp_req=jd_experience(jd); edu_req=jd_education(jd); resp=jd_responsibilities(jd)
        roadmap=ROADMAPS.get(role,ROADMAPS["Web Development"])
        courses=COURSES.get(role,COURSES["Data Science"])

    st.success(f"  Analysis complete — Detected Role: **{role}**")

    #  Header row 
    st.markdown("<hr>",unsafe_allow_html=True)
    h1,h2,h3=st.columns(3)
    h1.markdown(f'<div class="req-box"><div class="req-label">Detected Role</div><div style="color:#60a5fa;font-family:Syne,sans-serif;font-weight:700;font-size:1.05rem">{role}</div></div>',unsafe_allow_html=True)
    h2.markdown(f'<div class="req-box"><div class="req-label">Experience Required</div><div style="color:#e2e8f0;font-weight:500;font-size:.9rem">{exp_req}</div></div>',unsafe_allow_html=True)
    h3.markdown(f'<div class="req-box"><div class="req-label">Education</div><div style="color:#e2e8f0;font-weight:500;font-size:.84rem">{edu_req[:75] if len(edu_req)>75 else edu_req}</div></div>',unsafe_allow_html=True)

    #  Skills in JD 
    st.markdown("<hr>",unsafe_allow_html=True)
    section_header(f" Skills Identified in JD ({len(skills)})")
    if skills:
        st.markdown(f'<div style="line-height:2.4">{tags(skills,"jd-tag")}</div>',unsafe_allow_html=True)
    else:
        st.info("No specific skills extracted — the JD may be too generic.")

    #  Responsibilities 
    if resp:
        st.markdown("<hr>",unsafe_allow_html=True)
        section_header(" Key Responsibilities")
        for r in resp:
            st.markdown(f'<div style="display:flex;gap:10px;align-items:flex-start;margin-bottom:8px"><span style="color:#3b82f6;font-size:1rem;line-height:1.4">›</span><span style="color:#94a3b8;font-size:.86rem">{r}</span></div>',unsafe_allow_html=True)

    #  Gap analysis 
    role_all=set(SKILLS_DB.get(role,[]))
    jd_found={s.lower() for s in skills}
    critical=[s.title() for s in role_all if s.lower() not in jd_found][:10]
    if critical:
        st.markdown("<hr>",unsafe_allow_html=True)
        section_header(" Skills Often Expected (Not Mentioned in JD)","Commonly required for this role — add them to your resume regardless")
        st.markdown(f'<div style="line-height:2.4">{tags(critical,"rec-tag")}</div>',unsafe_allow_html=True)

    #  ROADMAP 
    st.markdown("<hr>",unsafe_allow_html=True)
    total_months=0
    for ph in roadmap:
        nums=re.findall(r'\d+',ph['duration'])
        if nums: total_months+=int(nums[-1])
    st.markdown(f"""
    <div style="margin-bottom:16px">
      <div style="font-family:Syne,sans-serif;font-size:1.5rem;font-weight:800;color:#e2e8f0"> How to Land This Job — Your Roadmap</div>
      <div style="color:#374151;font-size:.87rem;margin-top:4px">A phased plan to go from today to job-ready for a <strong style="color:#60a5fa">{role}</strong> role</div>
    </div>
    <div style="background:#0b1428;border:1px solid #1e3a5f;border-radius:12px;padding:14px 20px;margin-bottom:20px;display:flex;gap:28px;flex-wrap:wrap;align-items:center">
      <div><div style="font-size:.7rem;color:#3b82f6;font-weight:600;text-transform:uppercase;letter-spacing:1px">Estimated Timeline</div><div style="font-family:Syne,sans-serif;font-weight:700;color:#e2e8f0;font-size:1.15rem">{total_months} months to job-ready</div></div>
      <div><div style="font-size:.7rem;color:#a78bfa;font-weight:600;text-transform:uppercase;letter-spacing:1px">Learning Phases</div><div style="font-family:Syne,sans-serif;font-weight:700;color:#e2e8f0;font-size:1.15rem">{len(roadmap)} phases</div></div>
      <div><div style="font-size:.7rem;color:#4ade80;font-weight:600;text-transform:uppercase;letter-spacing:1px">Target Role</div><div style="font-family:Syne,sans-serif;font-weight:700;color:#4ade80;font-size:1.15rem">{role}</div></div>
    </div>
    """,unsafe_allow_html=True)

    for ph in roadmap:
        phase_card(ph)

    #  Interview tips 
    st.markdown("<hr>",unsafe_allow_html=True)
    section_header(" Interview Preparation")
    interview_tips=[
        ("Technical Round","#60a5fa","Practise coding/domain problems. For data roles: ML theory + SQL. For dev roles: DSA on LeetCode (easy→medium)."),
        ("System Design","#a78bfa","Study how large-scale systems work. Practice drawing architectures for common systems: URL shortener, chat app, feed."),
        ("Behavioural Round","#4ade80","Use the STAR method for every answer (Situation, Task, Action, Result). Prepare 5–6 strong stories in advance."),
        ("Portfolio Review","#fbbf24","Walk through 2 projects: explain the problem, your decisions, trade-offs, and measurable impact. Quantify everything."),
        ("Research the Company","#f87171","Know their product, tech stack, recent news, and mission. Prepare 3 thoughtful questions to ask at the end."),
    ]
    for title,color,text_ in interview_tips:
        st.markdown(f'<div style="background:#0c0e1e;border:1px solid #161a2e;border-left:3px solid {color};border-radius:8px;padding:12px 16px;margin-bottom:8px"><div style="color:{color};font-weight:600;font-size:.84rem;margin-bottom:4px">{title}</div><div style="color:#94a3b8;font-size:.84rem">{text_}</div></div>',unsafe_allow_html=True)

    #  Courses 
    st.markdown("<hr>",unsafe_allow_html=True)
    with st.expander("  Top Courses for This Role",expanded=False):
        for i,(title,plat,link) in enumerate(courses,1):
            st.markdown(f'<div style="display:flex;align-items:center;gap:12px;padding:10px 0;border-bottom:1px solid #161a2e"><div style="background:#0c1f3d;color:#3b82f6;font-weight:700;font-family:Syne,sans-serif;width:26px;height:26px;border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:.78rem;flex-shrink:0">{i}</div><div><a href="{link}" target="_blank" style="color:#60a5fa;text-decoration:none;font-weight:500">{title}</a><div style="font-size:.74rem;color:#374151">{plat}</div></div></div>',unsafe_allow_html=True)

def page_admin():
    st.markdown('<div class="pg-h">User panel</div>',unsafe_allow_html=True)
    st.markdown('<div class="pg-s">Recruiter & placement officer analytics dashboard</div>',unsafe_allow_html=True)

    if "admin" not in st.session_state: st.session_state.admin=False

    if not st.session_state.admin:
        _,lc,_=st.columns([1,1.2,1])
        with lc:
            st.markdown('<div class="card" style="margin-top:20px;padding:28px"><div style="font-family:Syne,sans-serif;font-size:1rem;font-weight:700;color:#e2e8f0;margin-bottom:4px;text-align:center">🔒 Secure Login</div><div style="color:#374151;font-size:.8rem;text-align:center;margin-bottom:18px">Default: <code>admin</code> / <code>admin123</code></div>',unsafe_allow_html=True)
            with st.form("login"):
                u=st.text_input("Username")
                p=st.text_input("Password",type="password")
                if st.form_submit_button("Login →",use_container_width=True):
                    if u==ADMIN_USER and p==ADMIN_PASS: st.session_state.admin=True; st.rerun()
                    else: st.error("Invalid credentials.")
            st.markdown('</div>',unsafe_allow_html=True)
        return

    r1,_,r2=st.columns([4,3,1])
    r1.markdown('<div style="font-size:.8rem;color:#374151;margin-top:8px">Logged in as <strong style="color:#60a5fa">admin</strong></div>',unsafe_allow_html=True)
    if r2.button("Logout"): st.session_state.admin=False; st.rerun()

    df=get_users(); dfb=get_feedback()

    # Metrics
    st.markdown("<hr>",unsafe_allow_html=True)
    m1,m2,m3,m4,m5=st.columns(5)
    avg_s=int(df['resume_score'].mean()) if len(df) else 0
    avg_r=round(dfb['feed_score'].mean(),1) if len(dfb) else 0.0
    top_r=df['Predicted_Field'].mode()[0] if len(df) else "—"
    for col,num,lbl in [(m1,len(df),"Resumes"),(m2,f"{avg_s}/100","Avg Score"),
                        (m3,len(dfb),"Feedback"),(m4,f"⭐{avg_r}","Avg Rating"),(m5,top_r,"Top Role")]:
        col.markdown(f'<div class="stat-box"><div class="stat-num">{num}</div><div class="stat-lbl">{lbl}</div></div>',unsafe_allow_html=True)

    if len(df)==0:
        st.info("No data yet — wait for candidates to analyse their resumes."); return

    st.markdown("<hr>",unsafe_allow_html=True)
    section_header(" Analytics")

    ch1,ch2=st.columns(2)
    with ch1:
        fig=px.histogram(df,x='resume_score',nbins=10,title='Score Distribution',color_discrete_sequence=['#3b82f6'])
        fig.update_layout(**CHART_STYLE,bargap=.1); fig.update_xaxes(gridcolor='#161a2e',title='Score'); fig.update_yaxes(gridcolor='#161a2e',title='Count')
        st.plotly_chart(fig,use_container_width=True)
    with ch2:
        rc=df['Predicted_Field'].value_counts().reset_index(); rc.columns=['Role','Count']
        fig=px.pie(rc,values='Count',names='Role',title='Role Distribution',
                   color_discrete_sequence=['#3b82f6','#8b5cf6','#06b6d4','#10b981','#f59e0b','#ef4444'])
        fig.update_layout(**CHART_STYLE); fig.update_traces(textposition='inside',textinfo='percent+label')
        st.plotly_chart(fig,use_container_width=True)

    ch3,ch4=st.columns(2)
    with ch3:
        lc=df['User_level'].value_counts().reset_index(); lc.columns=['Level','Count']
        fig=px.bar(lc,x='Level',y='Count',color='Level',title='Experience Levels',
                   color_discrete_map={'Fresher':'#10b981','Intermediate':'#f59e0b','Experienced':'#3b82f6'})
        fig.update_layout(**CHART_STYLE,showlegend=False); fig.update_xaxes(gridcolor='#161a2e'); fig.update_yaxes(gridcolor='#161a2e')
        st.plotly_chart(fig,use_container_width=True)
    with ch4:
        fig=px.box(df,x='Predicted_Field',y='resume_score',color='Predicted_Field',title='Score by Role',
                   color_discrete_sequence=['#3b82f6','#8b5cf6','#06b6d4','#10b981','#f59e0b','#ef4444'])
        fig.update_layout(**CHART_STYLE,showlegend=False); fig.update_xaxes(tickangle=25,gridcolor='#161a2e'); fig.update_yaxes(gridcolor='#161a2e')
        st.plotly_chart(fig,use_container_width=True)

    sk_text=" ".join(df['Actual_skills'].dropna().tolist())
    sk_list=[s.strip() for s in sk_text.split(',') if s.strip()]
    if sk_list:
        sf=pd.Series(sk_list).value_counts().head(15).reset_index(); sf.columns=['Skill','Count']
        fig=px.bar(sf,x='Count',y='Skill',orientation='h',title='Top 15 Skills Across Resumes',
                   color='Count',color_continuous_scale=[[0,'#1e3a5f'],[1,'#3b82f6']])
        fig.update_layout(**CHART_STYLE); fig.update_yaxes(categoryorder='total ascending',gridcolor='#161a2e'); fig.update_xaxes(gridcolor='#161a2e')
        st.plotly_chart(fig,use_container_width=True)

    st.markdown("<hr>",unsafe_allow_html=True)
    section_header(" All Resume Records")
    disp=['ID','Name','Email_ID','resume_score','Predicted_Field','User_level','Page_no','Timestamp']
    st.dataframe(df[disp],use_container_width=True,hide_index=True)
    st.download_button(" Export CSV",df.to_csv(index=False).encode(),"resume_data.csv","text/csv")

    if len(dfb)>0:
        st.markdown("<hr>",unsafe_allow_html=True)
        section_header(" User Feedback")
        st.dataframe(dfb,use_container_width=True,hide_index=True)

def main():
    st.set_page_config(page_title="ResumeAI",page_icon="🤖",layout="wide",initial_sidebar_state="expanded")
    init_db()
    st.markdown(CSS,unsafe_allow_html=True)
    page=render_sidebar()
    if "Resume" in page: page_resume()
    elif "JD"    in page: page_jd()
    elif "User" in page: page_admin()

if __name__=="__main__":
    main()
