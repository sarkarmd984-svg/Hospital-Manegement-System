import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import date
from decimal import Decimal, InvalidOperation
from database import Database
from security import hash_password, verify_password

BG = '#080F1D'; PANEL = '#101B2D'; PANEL2 = '#15243A'; LINE = '#263A56'
TEXT = '#EAF2FF'; MUTED = '#91A6C2'; CYAN = '#36D9F5'; BLUE = '#4C82FF'; GREEN = '#35D49A'; RED = '#FF647C'

PAGES = {
 'Patients': {'table':'patients','pk':'patient_id','fields':[('full_name','Full name','text'),('age','Age','number'),('gender','Gender','choice:Male|Female|Other'),('phone','Phone','text'),('address','Address','text')], 'cols':['patient_id','full_name','age','gender','phone','address'], 'heads':['ID','Patient','Age','Gender','Phone','Address'], 'roles':['admin','staff','doctor']},
 'Doctors': {'table':'doctors','pk':'doctor_id','fields':[('full_name','Doctor name','text'),('specialty','Specialty','text'),('phone','Phone','text'),('consultation_fee','Consultation fee','number')], 'cols':['doctor_id','full_name','specialty','phone','consultation_fee'], 'heads':['ID','Doctor','Specialty','Phone','Fee'], 'roles':['admin','staff']},
 'Appointments': {'table':'appointments','pk':'appointment_id','fields':[('patient_id','Patient ID','number'),('doctor_id','Doctor ID','number'),('appointment_date','Date YYYY-MM-DD','text'),('appointment_time','Time HH:MM','text'),('status','Status','choice:Scheduled|Completed|Cancelled')], 'cols':['appointment_id','patient_id','doctor_id','appointment_date','appointment_time','status'], 'heads':['ID','Patient ID','Doctor ID','Date','Time','Status'], 'roles':['admin','staff','doctor','patient']},
 'Billing': {'table':'bills','pk':'bill_id','fields':[('patient_id','Patient ID','number'),('description','Description','text'),('amount','Amount','number'),('payment_status','Payment status','choice:Unpaid|Paid|Partial')], 'cols':['bill_id','patient_id','description','amount','bill_date','payment_status'], 'heads':['ID','Patient ID','Description','Amount','Date','Status'], 'roles':['admin','staff','patient']},
 'Pharmacy': {'table':'medicines','pk':'medicine_id','fields':[('medicine_name','Medicine name','text'),('quantity','Quantity','number'),('unit_price','Unit price','number'),('expiry_date','Expiry YYYY-MM-DD','text')], 'cols':['medicine_id','medicine_name','quantity','unit_price','expiry_date'], 'heads':['ID','Medicine','Quantity','Unit price','Expiry'], 'roles':['admin','staff']},
 'Laboratory': {'table':'lab_tests','pk':'test_id','fields':[('patient_id','Patient ID','number'),('test_name','Test name','text'),('test_cost','Test cost','number'),('result','Result / notes','text'),('test_date','Date YYYY-MM-DD','text')], 'cols':['test_id','patient_id','test_name','test_cost','result','test_date'], 'heads':['ID','Patient ID','Test','Cost','Result','Date'], 'roles':['admin','staff','doctor','patient']},
}

class LoginWindow(tk.Tk):
    def __init__(self, db):
        super().__init__(); self.db=db
        self.title('HMS FUTURE 3000 | Secure Access'); self.geometry('520x500'); self.resizable(False,False); self.configure(bg=BG)
        self.place_center()
        tk.Label(self,text='HMS',bg=BG,fg=CYAN,font=('Segoe UI',34,'bold')).pack(pady=(34,0))
        tk.Label(self,text='F U T U R E   3 0 0 0',bg=BG,fg=MUTED,font=('Segoe UI',10,'bold')).pack(pady=(0,24))
        card=tk.Frame(self,bg=PANEL,highlightbackground=LINE,highlightthickness=1); card.pack(fill='x',padx=48,pady=8)
        tk.Label(card,text='SYSTEM AUTHENTICATION',bg=PANEL,fg=TEXT,font=('Segoe UI',12,'bold')).pack(anchor='w',padx=22,pady=(22,12))
        self.username=self.field(card,'USERNAME'); self.password=self.field(card,'PASSWORD',True)
        tk.Button(card,text='SIGN IN  →',command=self.login,bg=CYAN,fg='#04111D',activebackground='#7CEBFA',font=('Segoe UI',10,'bold'),relief='flat',cursor='hand2').pack(fill='x',padx=22,pady=(20,22),ipady=9)
        tk.Label(self,text='PostgreSQL  •  Role-based access  •  Local desktop system',bg=BG,fg=MUTED,font=('Segoe UI',8)).pack(pady=18)
        self.bind('<Return>',lambda e:self.login())
        if not self.db.one('SELECT user_id FROM users LIMIT 1'):
            self.after(300,self.first_admin)

    def place_center(self):
        self.update_idletasks(); x=(self.winfo_screenwidth()-520)//2; y=(self.winfo_screenheight()-500)//2; self.geometry(f'+{x}+{y}')
    def field(self,parent,label,secret=False):
        tk.Label(parent,text=label,bg=PANEL,fg=MUTED,font=('Segoe UI',8,'bold')).pack(anchor='w',padx=22,pady=(8,4))
        e=tk.Entry(parent,bg=PANEL2,fg=TEXT,insertbackground=TEXT,relief='flat',font=('Segoe UI',11),show='•' if secret else '')
        e.pack(fill='x',padx=22,ipady=10); return e
    def first_admin(self):
        messagebox.showinfo('First-time setup','No user account exists. Create your first administrator account now.')
        u=simpledialog.askstring('Create administrator','Choose admin username:',parent=self)
        if not u: self.destroy(); return
        p=simpledialog.askstring('Create administrator','Create a strong password (minimum 10 characters):',show='*',parent=self)
        if not p or len(p)<10:
            messagebox.showerror('Password','Password must contain at least 10 characters.'); self.destroy(); return
        try:
            self.db.query('INSERT INTO users(username,password_hash,role) VALUES (%s,%s,%s)',(u.strip(),hash_password(p),'admin'),False)
            self.username.insert(0,u.strip()); messagebox.showinfo('Ready','Administrator account created. Sign in to continue.')
        except Exception as e: messagebox.showerror('Setup error',str(e))
    def login(self):
        u=self.username.get().strip(); p=self.password.get()
        try:
            row=self.db.one('SELECT * FROM users WHERE username=%s AND is_active=TRUE',(u,))
            if not row or not verify_password(p,row['password_hash']):
                messagebox.showerror('Access denied','Username or password is incorrect.'); return
            self.db.log(u,'Signed in')
            self.destroy(); app=HospitalApp(self.db,dict(row)); app.mainloop()
        except Exception as e: messagebox.showerror('Login error',str(e))

class HospitalApp(tk.Tk):
    def __init__(self,db,user):
        super().__init__(); self.db=db; self.user=user; self.role=user['role']; self.username=user['username']; self.current_page=None
        self.title('HMS FUTURE 3000 | Hospital Management System'); self.geometry('1440x900'); self.minsize(1120,720); self.configure(bg=BG)
        self.style=ttk.Style(self); self.style.theme_use('clam')
        self.style.configure('Treeview',background=PANEL,fieldbackground=PANEL,foreground=TEXT,rowheight=32,borderwidth=0,font=('Segoe UI',9))
        self.style.configure('Treeview.Heading',background=PANEL2,foreground=CYAN,relief='flat',font=('Segoe UI',9,'bold'))
        self.style.map('Treeview',background=[('selected','#214D72')],foreground=[('selected','white')])
        self.build_shell(); self.show_dashboard()
        self.protocol('WM_DELETE_WINDOW',self.close)

    def build_shell(self):
        self.sidebar=tk.Frame(self,bg='#0B1525',width=238); self.sidebar.pack(side='left',fill='y'); self.sidebar.pack_propagate(False)
        brand=tk.Frame(self.sidebar,bg='#0B1525'); brand.pack(fill='x',padx=20,pady=(25,30))
        tk.Label(brand,text='HMS',bg='#0B1525',fg=CYAN,font=('Segoe UI',25,'bold')).pack(anchor='w')
        tk.Label(brand,text='FUTURE 3000  /  MEDTECH',bg='#0B1525',fg=MUTED,font=('Segoe UI',8,'bold')).pack(anchor='w')
        tk.Frame(self.sidebar,bg=LINE,height=1).pack(fill='x',padx=16,pady=(0,15))
        self.nav=tk.Frame(self.sidebar,bg='#0B1525'); self.nav.pack(fill='x',padx=12)
        pages=['Overview']
        pages += [name for name,meta in PAGES.items() if self.role in meta['roles']]
        if self.role=='admin': pages += ['User Access','Activity Log']
        for name in pages:
            b=tk.Button(self.nav,text='  ◈   '+name,anchor='w',command=lambda n=name:self.open_page(n),bg='#0B1525',fg=TEXT,activebackground=PANEL2,activeforeground=CYAN,relief='flat',font=('Segoe UI',10),cursor='hand2',padx=10,pady=12)
            b.pack(fill='x',pady=2)
        spacer=tk.Frame(self.sidebar,bg='#0B1525'); spacer.pack(fill='both',expand=True)
        tk.Label(self.sidebar,text=f'ACCOUNT  /  {self.role.upper()}',bg='#0B1525',fg=MUTED,font=('Segoe UI',8,'bold')).pack(anchor='w',padx=22,pady=(10,4))
        tk.Label(self.sidebar,text=self.username,bg='#0B1525',fg=TEXT,font=('Segoe UI',10,'bold')).pack(anchor='w',padx=22)
        tk.Button(self.sidebar,text='↪  Sign out',command=self.signout,bg='#17243A',fg='#FF9BA9',relief='flat',font=('Segoe UI',9,'bold'),pady=10,cursor='hand2').pack(fill='x',padx=14,pady=18)
        self.main=tk.Frame(self,bg=BG); self.main.pack(side='left',fill='both',expand=True)
        top=tk.Frame(self.main,bg=BG); top.pack(fill='x',padx=30,pady=(24,14))
        self.page_title=tk.Label(top,text='COMMAND CENTER',bg=BG,fg=TEXT,font=('Segoe UI',22,'bold')); self.page_title.pack(side='left')
        self.page_sub=tk.Label(top,text='SYSTEM ONLINE',bg=BG,fg=CYAN,font=('Segoe UI',9,'bold')); self.page_sub.pack(side='right')
        self.content=tk.Frame(self.main,bg=BG); self.content.pack(fill='both',expand=True,padx=30,pady=(0,22))
        self.status=tk.Label(self.main,text=f'● POSTGRESQL  |  {self.db.conn.info.host}:{self.db.conn.info.port}  |  DATABASE {self.db.conn.info.dbname}  |  SECURE SESSION',bg='#0B1525',fg=MUTED,anchor='w',padx=18,pady=9,font=('Segoe UI',8,'bold')); self.status.pack(fill='x',side='bottom')

    def clear(self):
        for w in self.content.winfo_children(): w.destroy()
    def header(self,title,sub):
        self.page_title.config(text=title.upper()); self.page_sub.config(text=sub.upper())
    def card(self,parent,title,value,accent=CYAN,foot='LIVE DATABASE'):
        box=tk.Frame(parent,bg=PANEL,highlightbackground=LINE,highlightthickness=1); box.pack(side='left',fill='both',expand=True,padx=6)
        tk.Label(box,text=title.upper(),bg=PANEL,fg=MUTED,font=('Segoe UI',8,'bold')).pack(anchor='w',padx=17,pady=(15,4))
        tk.Label(box,text=str(value),bg=PANEL,fg=accent,font=('Segoe UI',25,'bold')).pack(anchor='w',padx=17)
        tk.Label(box,text=foot,bg=PANEL,fg=MUTED,font=('Segoe UI',8)).pack(anchor='w',padx=17,pady=(2,14))
    def show_dashboard(self):
        self.current_page='Overview'; self.clear(); self.header('Command Center','Live hospital intelligence')
        tk.Label(self.content,text=f'WELCOME BACK, {self.username.upper()}',bg=BG,fg=TEXT,font=('Segoe UI',15,'bold')).pack(anchor='w',pady=(6,4))
        tk.Label(self.content,text='Operational overview • PostgreSQL-connected environment',bg=BG,fg=MUTED,font=('Segoe UI',9)).pack(anchor='w',pady=(0,18))
        row=tk.Frame(self.content,bg=BG); row.pack(fill='x',pady=(0,18))
        def count(sql,params=()):
            r=self.db.one(sql,params); return r['n'] if r else 0
        if self.role=='patient' and self.user.get('patient_id'):
            pid=self.user['patient_id']; vals=[('My Appointments',count('SELECT COUNT(*) n FROM appointments WHERE patient_id=%s',(pid,)),CYAN),('My Bills',count('SELECT COUNT(*) n FROM bills WHERE patient_id=%s',(pid,)),BLUE),('My Lab Tests',count('SELECT COUNT(*) n FROM lab_tests WHERE patient_id=%s',(pid,)),GREEN)]
        elif self.role=='doctor' and self.user.get('doctor_id'):
            did=self.user['doctor_id']; vals=[('My Appointments',count('SELECT COUNT(*) n FROM appointments WHERE doctor_id=%s',(did,)),CYAN),('Patients Seen',count('SELECT COUNT(DISTINCT patient_id) n FROM appointments WHERE doctor_id=%s',(did,)),BLUE),('Lab Tests',count('SELECT COUNT(*) n FROM lab_tests'),GREEN)]
        else:
            vals=[('Patients',count('SELECT COUNT(*) n FROM patients'),CYAN),('Doctors',count('SELECT COUNT(*) n FROM doctors'),BLUE),('Appointments',count('SELECT COUNT(*) n FROM appointments'),GREEN),('Unpaid Bills',count("SELECT COUNT(*) n FROM bills WHERE payment_status <> 'Paid'"),RED)]
        for title,val,color in vals:self.card(row,title,val,color)
        lower=tk.Frame(self.content,bg=BG); lower.pack(fill='both',expand=True)
        left=tk.Frame(lower,bg=PANEL,highlightbackground=LINE,highlightthickness=1); left.pack(side='left',fill='both',expand=True,padx=(0,8))
        tk.Label(left,text='UPCOMING APPOINTMENTS',bg=PANEL,fg=CYAN,font=('Segoe UI',10,'bold')).pack(anchor='w',padx=16,pady=14)
        tree=ttk.Treeview(left,columns=('id','patient','doctor','date','time','status'),show='headings',height=11)
        for c,h in zip(('id','patient','doctor','date','time','status'),('ID','PATIENT','DOCTOR','DATE','TIME','STATUS')):tree.heading(c,text=h);tree.column(c,width=110,anchor='center')
        tree.pack(fill='both',expand=True,padx=12,pady=(0,12))
        sql='''SELECT a.appointment_id,p.full_name patient,d.full_name doctor,a.appointment_date,a.appointment_time,a.status FROM appointments a JOIN patients p ON p.patient_id=a.patient_id JOIN doctors d ON d.doctor_id=a.doctor_id WHERE a.appointment_date >= CURRENT_DATE'''
        params=()
        if self.role=='patient':sql+=' AND a.patient_id=%s';params=(self.user.get('patient_id') or -1,)
        elif self.role=='doctor':sql+=' AND a.doctor_id=%s';params=(self.user.get('doctor_id') or -1,)
        sql+=' ORDER BY a.appointment_date,a.appointment_time LIMIT 15'
        for r in self.db.query(sql,params):tree.insert('','end',values=tuple(r.values()))
        right=tk.Frame(lower,bg=PANEL,highlightbackground=LINE,highlightthickness=1,width=250);right.pack(side='right',fill='y',padx=(8,0));right.pack_propagate(False)
        tk.Label(right,text='SYSTEM STATUS',bg=PANEL,fg=CYAN,font=('Segoe UI',10,'bold')).pack(anchor='w',padx=16,pady=14)
        for label,val in [('DATABASE','CONNECTED'),('ACCESS ROLE',self.role.upper()),('APP VERSION','V3.0.0'),('SECURITY','PBKDF2 SHA-256')]:
            tk.Label(right,text=label,bg=PANEL,fg=MUTED,font=('Segoe UI',8,'bold')).pack(anchor='w',padx=16,pady=(10,1));tk.Label(right,text=val,bg=PANEL,fg=GREEN,font=('Segoe UI',9,'bold')).pack(anchor='w',padx=16)
        tk.Label(right,text='Use the left navigation to manage permitted hospital modules.',bg=PANEL,fg=MUTED,wraplength=210,justify='left',font=('Segoe UI',8)).pack(anchor='w',padx=16,pady=20)

    def open_page(self,name):
        if name=='Overview':return self.show_dashboard()
        if name in PAGES:return self.show_module(name)
        if name=='User Access':return self.show_users()
        if name=='Activity Log':return self.show_logs()

    def show_module(self,name):
        meta=PAGES[name]
        if self.role not in meta['roles']:return
        self.current_page=name;self.clear();self.header(name,'Record management / PostgreSQL')
        form=tk.Frame(self.content,bg=PANEL,highlightbackground=LINE,highlightthickness=1);form.pack(fill='x',pady=(0,14))
        tk.Label(form,text=f'{name.upper()}  /  RECORD DETAILS',bg=PANEL,fg=CYAN,font=('Segoe UI',9,'bold')).pack(anchor='w',padx=16,pady=(12,4))
        self.form_vars={}; fields=meta['fields']; grid=tk.Frame(form,bg=PANEL);grid.pack(fill='x',padx=10,pady=8)
        for i,(key,label,kind) in enumerate(fields):
            cell=tk.Frame(grid,bg=PANEL);cell.grid(row=i//4,column=i%4,sticky='ew',padx=6,pady=6);grid.columnconfigure(i%4,weight=1)
            tk.Label(cell,text=label.upper(),bg=PANEL,fg=MUTED,font=('Segoe UI',8,'bold')).pack(anchor='w')
            if kind.startswith('choice:'):
                var=tk.StringVar(value=kind.split(':',1)[1].split('|')[0]);w=ttk.Combobox(cell,textvariable=var,values=kind.split(':',1)[1].split('|'),state='readonly',width=22)
            else:
                var=tk.StringVar();w=tk.Entry(cell,textvariable=var,bg=PANEL2,fg=TEXT,insertbackground=TEXT,relief='flat',font=('Segoe UI',9))
            w.pack(fill='x',ipady=7,pady=(4,0));self.form_vars[key]=var
        actions=tk.Frame(form,bg=PANEL);actions.pack(fill='x',padx=14,pady=(2,12))
        self.selected_id=None
        for label,cmd,color in [('＋  SAVE RECORD',self.save_record,CYAN),('UPDATE SELECTED',self.update_record,BLUE),('DELETE SELECTED',self.delete_record,RED),('CLEAR FORM',self.clear_form,MUTED),('↻ REFRESH',self.refresh_table,GREEN)]:
            allowed = not (self.role == 'patient' and name in ('Billing', 'Laboratory') and label.startswith('＋'))
            tk.Button(actions,text=label,command=cmd,state='normal' if allowed else 'disabled',bg=color,fg='#06111F' if color in (CYAN,GREEN,MUTED) else 'white',relief='flat',font=('Segoe UI',8,'bold'),cursor='hand2',padx=12,pady=8).pack(side='left',padx=4)
        searchbar=tk.Frame(self.content,bg=BG);searchbar.pack(fill='x',pady=(0,8));tk.Label(searchbar,text='SEARCH RECORDS',bg=BG,fg=MUTED,font=('Segoe UI',8,'bold')).pack(side='left')
        self.search_var=tk.StringVar();ent=tk.Entry(searchbar,textvariable=self.search_var,bg=PANEL,fg=TEXT,insertbackground=TEXT,relief='flat',width=34);ent.pack(side='left',padx=10,ipady=6);ent.bind('<KeyRelease>',lambda e:self.refresh_table())
        wrap=tk.Frame(self.content,bg=PANEL,highlightbackground=LINE,highlightthickness=1);wrap.pack(fill='both',expand=True)
        self.tree=ttk.Treeview(wrap,columns=meta['cols'],show='headings')
        for c,h in zip(meta['cols'],meta['heads']):self.tree.heading(c,text=h.upper());self.tree.column(c,width=135,anchor='center')
        sy=ttk.Scrollbar(wrap,orient='vertical',command=self.tree.yview);sx=ttk.Scrollbar(wrap,orient='horizontal',command=self.tree.xview);self.tree.configure(yscrollcommand=sy.set,xscrollcommand=sx.set)
        self.tree.grid(row=0,column=0,sticky='nsew',padx=(10,0),pady=10);sy.grid(row=0,column=1,sticky='ns',pady=10);sx.grid(row=1,column=0,sticky='ew',padx=10);wrap.rowconfigure(0,weight=1);wrap.columnconfigure(0,weight=1)
        self.tree.bind('<<TreeviewSelect>>',self.select_record);self.refresh_table()

    def query_for_page(self):
        name=self.current_page;meta=PAGES[name];table=meta['table'];cols=meta['cols']
        if name=='Appointments':
            sql='SELECT appointment_id,patient_id,doctor_id,appointment_date,appointment_time,status FROM appointments';params=[]
            if self.role=='patient':sql+=' WHERE patient_id=%s';params.append(self.user.get('patient_id') or -1)
            elif self.role=='doctor':sql+=' WHERE doctor_id=%s';params.append(self.user.get('doctor_id') or -1)
        elif name=='Billing':
            sql='SELECT bill_id,patient_id,description,amount,bill_date,payment_status FROM bills';params=[]
            if self.role=='patient':sql+=' WHERE patient_id=%s';params.append(self.user.get('patient_id') or -1)
        elif name=='Laboratory':
            sql='SELECT test_id,patient_id,test_name,test_cost,result,test_date FROM lab_tests';params=[]
            if self.role=='patient':sql+=' WHERE patient_id=%s';params.append(self.user.get('patient_id') or -1)
        else:sql=f'SELECT {", ".join(cols)} FROM {table}';params=[]
        if self.search_var.get().strip():
            term='%'+self.search_var.get().strip()+'%';where=' OR '.join([f'CAST({c} AS TEXT) ILIKE %s' for c in cols if c not in ('appointment_time',)])
            sql+=(' AND ' if ' WHERE ' in sql else ' WHERE ')+f'({where})';params += [term]*len([c for c in cols if c not in ('appointment_time',)])
        sql+=f' ORDER BY {meta["pk"]} DESC LIMIT 500'
        return sql,params

    def refresh_table(self):
        if not hasattr(self,'tree') or not self.tree.winfo_exists():return
        meta=PAGES[self.current_page]
        try:
            sql,params=self.query_for_page();rows=self.db.query(sql,params)
            self.tree.delete(*self.tree.get_children())
            for r in rows:self.tree.insert('','end',values=[r.get(c) for c in meta['cols']])
        except Exception as e:messagebox.showerror('Load error',str(e))

    def select_record(self,_=None):
        sel=self.tree.selection()
        if not sel:return
        vals=self.tree.item(sel[0],'values');meta=PAGES[self.current_page];self.selected_id=vals[0]
        for (key,_,_),val in zip(meta['fields'],[dict(zip(meta['cols'],vals)).get(k,'') for k,_,_ in meta['fields']]):
            self.form_vars[key].set('' if val is None else str(val))

    def values_from_form(self):
        meta=PAGES[self.current_page];out=[]
        for key,label,kind in meta['fields']:
            v=self.form_vars[key].get().strip()
            if key in ('full_name','medicine_name','test_name','description') and not v:raise ValueError(f'{label} is required.')
            if key in ('age','patient_id','doctor_id','quantity') and v:v=int(v)
            if key in ('consultation_fee','amount','unit_price','test_cost') and v:v=Decimal(v)
            if key in ('appointment_date','test_date','expiry_date') and not v and key in ('appointment_date','test_date'):raise ValueError(f'{label} is required.')
            out.append(v or None)
        return out

    def save_record(self):
        try:
            meta=PAGES[self.current_page];values=self.values_from_form();cols=[x[0] for x in meta['fields']]
            if self.role=='patient' and 'patient_id' in cols:values[cols.index('patient_id')]=self.user.get('patient_id')
            if self.role=='doctor' and self.current_page=='Appointments':values[cols.index('doctor_id')]=self.user.get('doctor_id')
            sql=f'INSERT INTO {meta["table"]} ({", ".join(cols)}) VALUES ({", ".join(["%s"]*len(cols))})'
            self.db.query(sql,tuple(values),False);self.db.log(self.username,f'Created {self.current_page} record');self.clear_form();self.refresh_table();messagebox.showinfo('Saved','Record saved successfully.')
        except Exception as e:messagebox.showerror('Save failed',str(e))

    def update_record(self):
        if self.role!='admin':messagebox.showwarning('Permission','Only administrators can update existing records.');return
        if not self.selected_id:messagebox.showwarning('Select','Select a record first.');return
        try:
            meta=PAGES[self.current_page];cols=[x[0] for x in meta['fields']];vals=self.values_from_form();sets=', '.join(f'{c}=%s' for c in cols)
            self.db.query(f'UPDATE {meta["table"]} SET {sets} WHERE {meta["pk"]}=%s',tuple(vals+[self.selected_id]),False);self.db.log(self.username,f'Updated {self.current_page} record {self.selected_id}');self.refresh_table();messagebox.showinfo('Updated','Record updated.')
        except Exception as e:messagebox.showerror('Update failed',str(e))

    def delete_record(self):
        if self.role!='admin':messagebox.showwarning('Permission','Only administrators can delete records.');return
        if not self.selected_id:messagebox.showwarning('Select','Select a record first.');return
        if messagebox.askyesno('Confirm deletion',f'Delete selected {self.current_page.lower()} record?'):
            try:
                meta=PAGES[self.current_page];self.db.query(f'DELETE FROM {meta["table"]} WHERE {meta["pk"]}=%s',(self.selected_id,),False);self.db.log(self.username,f'Deleted {self.current_page} record {self.selected_id}');self.clear_form();self.refresh_table()
            except Exception as e:messagebox.showerror('Delete failed',str(e))
    def clear_form(self):
        self.selected_id=None
        for v in self.form_vars.values():v.set('')

    def show_users(self):
        self.current_page='User Access';self.clear();self.header('User Access','Administrator security console')
        panel=tk.Frame(self.content,bg=PANEL,highlightbackground=LINE,highlightthickness=1);panel.pack(fill='x',pady=(0,14))
        self.u_name=tk.StringVar();self.u_pass=tk.StringVar();self.u_role=tk.StringVar(value='staff');self.u_link=tk.StringVar()
        for i,(label,var,choices) in enumerate([('USERNAME',self.u_name,None),('TEMPORARY PASSWORD',self.u_pass,None),('ROLE',self.u_role,['admin','staff','doctor','patient']),('LINKED PROFILE ID (OPTIONAL)',self.u_link,None)]):
            c=tk.Frame(panel,bg=PANEL);c.grid(row=0,column=i,sticky='ew',padx=10,pady=16);panel.columnconfigure(i,weight=1);tk.Label(c,text=label,bg=PANEL,fg=MUTED,font=('Segoe UI',8,'bold')).pack(anchor='w')
            if choices:w=ttk.Combobox(c,textvariable=var,values=choices,state='readonly',width=18)
            else:w=tk.Entry(c,textvariable=var,bg=PANEL2,fg=TEXT,insertbackground=TEXT,relief='flat',show='•' if var is self.u_pass else '')
            w.pack(fill='x',ipady=7,pady=4)
        tk.Button(panel,text='＋ CREATE USER',command=self.create_user,bg=CYAN,fg=BG,relief='flat',font=('Segoe UI',8,'bold'),pady=9).grid(row=1,column=0,padx=12,pady=(0,14),sticky='ew')
        tk.Button(panel,text='RESET PASSWORD',command=self.reset_user_password,bg=BLUE,fg='white',relief='flat',font=('Segoe UI',8,'bold'),pady=9).grid(row=1,column=1,padx=12,pady=(0,14),sticky='ew')
        tk.Button(panel,text='ENABLE / DISABLE',command=self.toggle_user,bg=RED,fg='white',relief='flat',font=('Segoe UI',8,'bold'),pady=9).grid(row=1,column=2,padx=12,pady=(0,14),sticky='ew')
        wrap=tk.Frame(self.content,bg=PANEL);wrap.pack(fill='both',expand=True);self.user_tree=ttk.Treeview(wrap,columns=('id','username','role','patient','doctor','active','created'),show='headings')
        for c,h in zip(('id','username','role','patient','doctor','active','created'),('ID','Username','Role','Patient ID','Doctor ID','Active','Created')):self.user_tree.heading(c,text=h);self.user_tree.column(c,width=130,anchor='center')
        self.user_tree.pack(fill='both',expand=True,padx=12,pady=12);self.load_users()
    def load_users(self):
        self.user_tree.delete(*self.user_tree.get_children())
        for r in self.db.query('SELECT user_id,username,role,patient_id,doctor_id,is_active,created_at FROM users ORDER BY user_id DESC'):
            self.user_tree.insert('','end',values=tuple(r.values()))
    def create_user(self):
        u=self.u_name.get().strip();p=self.u_pass.get();role=self.u_role.get();link=self.u_link.get().strip()
        if not u or len(p)<10:messagebox.showerror('Validation','Username required; password must be at least 10 characters.');return
        try:
            patient_id=int(link) if role=='patient' and link else None;doctor_id=int(link) if role=='doctor' and link else None
            self.db.query('INSERT INTO users(username,password_hash,role,patient_id,doctor_id) VALUES (%s,%s,%s,%s,%s)',(u,hash_password(p),role,patient_id,doctor_id),False);self.db.log(self.username,f'Created user {u} ({role})');self.load_users();messagebox.showinfo('Created','User account created.')
        except Exception as e:messagebox.showerror('Create user failed',str(e))
    def reset_user_password(self):
        sel=self.user_tree.selection()
        if not sel:messagebox.showwarning('Select','Select a user.');return
        uid=self.user_tree.item(sel[0],'values')[0];p=simpledialog.askstring('Reset password','New password (minimum 10 characters):',show='*',parent=self)
        if not p:return
        if len(p)<10:messagebox.showerror('Password','Use at least 10 characters.');return
        self.db.query('UPDATE users SET password_hash=%s WHERE user_id=%s',(hash_password(p),uid),False);self.db.log(self.username,f'Reset password for user id {uid}');self.load_users()
    def toggle_user(self):
        sel=self.user_tree.selection()
        if not sel:messagebox.showwarning('Select','Select a user.');return
        uid,username,role,*_=self.user_tree.item(sel[0],'values')
        if username==self.username:messagebox.showwarning('Not allowed','You cannot disable your own active session.');return
        self.db.query('UPDATE users SET is_active=NOT is_active WHERE user_id=%s',(uid,),False);self.db.log(self.username,f'Toggled account status for {username}');self.load_users()
    def show_logs(self):
        self.current_page='Activity Log';self.clear();self.header('Activity Log','Audit trail / administrator only')
        wrap=tk.Frame(self.content,bg=PANEL);wrap.pack(fill='both',expand=True);tree=ttk.Treeview(wrap,columns=('id','user','action','time'),show='headings')
        for c,h in zip(('id','user','action','time'),('ID','USER','ACTION','TIMESTAMP')):tree.heading(c,text=h);tree.column(c,width=180,anchor='w')
        tree.pack(fill='both',expand=True,padx=12,pady=12)
        for r in self.db.query('SELECT log_id,username,action,created_at FROM audit_logs ORDER BY log_id DESC LIMIT 500'):tree.insert('','end',values=tuple(r.values()))
    def signout(self):
        self.db.log(self.username,'Signed out');self.destroy();LoginWindow(self.db).mainloop()
    def close(self):
        try:self.db.log(self.username,'Closed application')
        except Exception:pass
        self.db.close();self.destroy()

if __name__=='__main__':
    try:
        db=Database()
    except Exception as exc:
        root=tk.Tk();root.withdraw();messagebox.showerror('PostgreSQL Connection Failed','Cannot connect to hospital_db. Check PostgreSQL service and .env settings.\n\n'+str(exc));raise SystemExit(1)
    LoginWindow(db).mainloop()
    if not db.conn.closed:db.close()
