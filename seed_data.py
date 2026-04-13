"""
seed_data.py — Populate the database with sample questions.
Run once after app.py creates the DB: python seed_data.py
"""

import sqlite3

DB_PATH = 'exam_system.db'

def get_db():
    conn = sqlite3.connect(DB_PATH)
    return conn

# ─── Sample Questions ────────────────────────────────────────
QUESTIONS = [

    # ── PYTHON MCQ (6) ──
    ('Python','MCQ','What is the output of print(type([]))?',
     'list','class list','<class list>','<class \'list\'>','D'),
    ('Python','MCQ','Which keyword is used to define a function in Python?',
     'func','def','define','function','B'),
    ('Python','MCQ','What does the `len()` function return?',
     'The last element','The data type','The number of items','The memory address','C'),
    ('Python','MCQ','Which of these is an immutable data type?',
     'list','dict','set','tuple','D'),
    ('Python','MCQ','What is the result of 10 // 3 in Python?',
     '3.33','3','4','1','B'),
    ('Python','MCQ','Which method adds an element to the end of a list?',
     'add()','insert()','append()','extend()','C'),

    # ── PYTHON WRITING (6) ──
    ('Python','Writing','Explain what a Python decorator is and how it works.',
     None,None,None,None,'decorator,function,wrapper,@,syntax,higher order'),
    ('Python','Writing','What is the difference between a list and a tuple in Python?',
     None,None,None,None,'mutable,immutable,list,tuple,ordered,brackets,parentheses'),
    ('Python','Writing','Describe what OOP is and its four main principles.',
     None,None,None,None,'object,class,inheritance,polymorphism,encapsulation,abstraction'),
    ('Python','Writing','What is a Python generator and when would you use it?',
     None,None,None,None,'generator,yield,iterator,lazy,memory,sequence'),
    ('Python','Writing','Explain exception handling in Python.',
     None,None,None,None,'try,except,finally,raise,exception,error'),
    ('Python','Writing','What is list comprehension and give an example.',
     None,None,None,None,'list comprehension,iteration,filter,expression,square brackets'),

    # ── JAVA MCQ (6) ──
    ('Java','MCQ','Which of these is not a Java primitive type?',
     'int','float','String','boolean','C'),
    ('Java','MCQ','What does JVM stand for?',
     'Java Variable Machine','Java Virtual Memory','Java Visual Model','Java Virtual Machine','D'),
    ('Java','MCQ','Which keyword prevents a class from being subclassed?',
     'static','abstract','final','private','C'),
    ('Java','MCQ','What is the default value of an int variable in Java?',
     'null','1','undefined','0','D'),
    ('Java','MCQ','Which of these is used to handle exceptions in Java?',
     'handle-catch','try-catch','error-catch','attempt-catch','B'),
    ('Java','MCQ','What is the size of an int in Java?',
     '16 bits','32 bits','64 bits','8 bits','B'),

    # ── JAVA WRITING (6) ──
    ('Java','Writing','Explain the concept of inheritance in Java.',
     None,None,None,None,'inheritance,extends,superclass,subclass,override,reuse'),
    ('Java','Writing','What is the difference between abstract class and interface?',
     None,None,None,None,'abstract,interface,implements,extends,multiple,default,method'),
    ('Java','Writing','Describe the Java memory model: heap and stack.',
     None,None,None,None,'heap,stack,memory,objects,local variables,garbage collection'),
    ('Java','Writing','What is polymorphism in Java?',
     None,None,None,None,'polymorphism,overloading,overriding,method,compile,runtime'),
    ('Java','Writing','Explain Java collections framework.',
     None,None,None,None,'collection,list,set,map,arraylist,hashmap,iterator'),
    ('Java','Writing','What are access modifiers in Java?',
     None,None,None,None,'public,private,protected,default,access,modifier,encapsulation'),

    # ── OS MCQ (6) ──
    ('OS','MCQ','What does CPU stand for?',
     'Central Process Unit','Core Processing Unit','Central Processing Unit','Computer Processing Unit','C'),
    ('OS','MCQ','Which scheduling algorithm gives the shortest job first?',
     'FCFS','Round Robin','SJF','Priority','C'),
    ('OS','MCQ','What is a deadlock?',
     'A running process','A sleeping process','Two processes waiting for each other indefinitely','A terminated process','C'),
    ('OS','MCQ','Which of these is a non-preemptive scheduling algorithm?',
     'Round Robin','FCFS','Shortest Remaining Time','Priority Preemptive','B'),
    ('OS','MCQ','Virtual memory is a technique that allows:',
     'Multiple CPUs','Running more programs than physical RAM allows','Faster disk I/O','Preventing deadlocks','B'),
    ('OS','MCQ','Which system call creates a new process in Unix?',
     'exec()','create()','spawn()','fork()','D'),

    # ── OS WRITING (6) ──
    ('OS','Writing','Explain what a process is and how it differs from a thread.',
     None,None,None,None,'process,thread,execution,memory,resources,context switch,lightweight'),
    ('OS','Writing','What is virtual memory and how does paging work?',
     None,None,None,None,'virtual,memory,paging,page,frame,swap,address,translation'),
    ('OS','Writing','Describe the four conditions required for a deadlock.',
     None,None,None,None,'mutual exclusion,hold and wait,no preemption,circular wait,deadlock,condition'),
    ('OS','Writing','Explain different CPU scheduling algorithms.',
     None,None,None,None,'FCFS,SJF,round robin,priority,preemptive,non-preemptive,burst time'),
    ('OS','Writing','What is the difference between internal and external fragmentation?',
     None,None,None,None,'fragmentation,internal,external,memory,allocation,wasted,compaction'),
    ('OS','Writing','Explain the role of an operating system.',
     None,None,None,None,'OS,resource management,process,memory,file system,hardware,interface'),

    # ── SQL MCQ (6) ──
    ('SQL','MCQ','Which SQL command is used to retrieve data?',
     'GET','FETCH','SELECT','RETRIEVE','C'),
    ('SQL','MCQ','Which clause filters rows after grouping?',
     'WHERE','FILTER','HAVING','GROUP','C'),
    ('SQL','MCQ','What does PRIMARY KEY ensure?',
     'No duplicate columns','All nulls','Unique and non-null values','Foreign references','C'),
    ('SQL','MCQ','Which JOIN returns all rows from both tables?',
     'INNER JOIN','LEFT JOIN','RIGHT JOIN','FULL OUTER JOIN','D'),
    ('SQL','MCQ','Which SQL function returns the number of rows?',
     'SUM()','AVG()','COUNT()','TOTAL()','C'),
    ('SQL','MCQ','What does NULL represent in SQL?',
     'Zero','Empty string','Unknown/missing value','False','C'),

    # ── SQL WRITING (6) ──
    ('SQL','Writing','Explain the difference between WHERE and HAVING clauses.',
     None,None,None,None,'WHERE,HAVING,GROUP BY,filter,aggregate,rows,condition'),
    ('SQL','Writing','What are SQL joins and describe the types.',
     None,None,None,None,'join,inner,left,right,full,outer,cross,table,relationship'),
    ('SQL','Writing','Explain normalization and its normal forms.',
     None,None,None,None,'normalization,1NF,2NF,3NF,redundancy,dependency,relation'),
    ('SQL','Writing','What is indexing in SQL and why is it used?',
     None,None,None,None,'index,performance,speed,query,B-tree,search,column'),
    ('SQL','Writing','Explain ACID properties in database transactions.',
     None,None,None,None,'atomicity,consistency,isolation,durability,transaction,ACID'),
    ('SQL','Writing','What is the difference between DELETE, TRUNCATE, and DROP?',
     None,None,None,None,'DELETE,TRUNCATE,DROP,table,rows,rollback,DDL,DML'),

    # ── JAVASCRIPT MCQ (6) ──
    ('JavaScript','MCQ','Which of these is not a valid JavaScript data type?',
     'undefined','symbol','float','bigint','C'),
    ('JavaScript','MCQ','What does === check in JavaScript?',
     'Only value','Only type','Both value and type','Neither','C'),
    ('JavaScript','MCQ','Which keyword declares a block-scoped variable?',
     'var','def','let','variable','C'),
    ('JavaScript','MCQ','What does DOM stand for?',
     'Document Object Model','Data Object Module','Document Oriented Model','Data Oriented Module','A'),
    ('JavaScript','MCQ','Which method converts JSON string to object?',
     'JSON.convert()','JSON.parse()','JSON.stringify()','JSON.toObject()','B'),
    ('JavaScript','MCQ','What is the result of typeof null in JavaScript?',
     '"null"','"undefined"','"object"','"NaN"','C'),

    # ── JAVASCRIPT WRITING (6) ──
    ('JavaScript','Writing','Explain closures in JavaScript.',
     None,None,None,None,'closure,function,scope,variable,inner,outer,lexical'),
    ('JavaScript','Writing','What is the difference between var, let, and const?',
     None,None,None,None,'var,let,const,scope,hoisting,block,function,reassign'),
    ('JavaScript','Writing','Explain asynchronous JavaScript: callbacks, promises, async/await.',
     None,None,None,None,'async,await,promise,callback,asynchronous,event loop,then'),
    ('JavaScript','Writing','What is the event loop in JavaScript?',
     None,None,None,None,'event loop,call stack,queue,non-blocking,single thread,task'),
    ('JavaScript','Writing','Explain prototypal inheritance in JavaScript.',
     None,None,None,None,'prototype,inheritance,chain,object,__proto__,constructor'),
    ('JavaScript','Writing','What are arrow functions and how do they differ from regular functions?',
     None,None,None,None,'arrow,function,this,syntax,lexical,binding,concise'),
]

def seed():
    conn = get_db()
    c = conn.cursor()
    count = 0
    for row in QUESTIONS:
        subject, q_type, q_text, opt_a, opt_b, opt_c, opt_d, answer = row
        c.execute('''
            INSERT INTO questions
            (subject, question_type, question_text, option_a, option_b, option_c, option_d, correct_answer)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (subject, q_type, q_text, opt_a, opt_b, opt_c, opt_d, answer))
        count += 1
    conn.commit()
    conn.close()
    print(f"✅ Seeded {count} questions successfully.")

if __name__ == '__main__':
    seed()
