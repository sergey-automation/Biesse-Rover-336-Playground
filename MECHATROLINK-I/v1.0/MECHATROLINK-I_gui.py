# -*- coding: utf-8 -*-
"""MECHATROLINK-I v1: автономный диагностический пульт (Python 3, Tkinter).
Не открывает COM/USB, не формирует и не передаёт команды на оборудование.
"""
import datetime as dt
import json
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

ROOT = Path(__file__).resolve().parent
PREFIX = 'MECHATROLINK-I_'
FILES = {k: ROOT / (PREFIX + k + '.json') for k in
         ('command_list', 'devices', 'settings', 'command_format', 'parameters')}
UNKNOWN = '—'
STAGES = {'Все': None, 'Этап 1': 1, 'Этап 2': 2, 'Этап 3': 3, 'Не поддерживаются': -1}
STATUS = {'unknown': 'Неизвестен', 'partial': 'Частичный', 'unsupported': 'Не поддерживается', 'complete': 'Полный'}


def display(value):
    if value is None: return UNKNOWN
    if isinstance(value, bool): return 'Да' if value else 'Нет'
    if isinstance(value, (dict, list)): return json.dumps(value, ensure_ascii=False)
    return str(value)


def pretty(value):
    return json.dumps(value, ensure_ascii=False, indent=2)


def load_project():
    data = {}
    for key, path in FILES.items():
        with path.open(encoding='utf-8-sig') as f:
            data[key] = json.load(f)
        if not isinstance(data[key], dict) or data[key].get('protocol') != 'MECHATROLINK-I':
            raise ValueError(f'{path.name}: неверный протокол или структура')
    for key, field, ident in [('command_list','commands','code'), ('command_format','commands','code'),
                              ('devices','devices','axis'), ('parameters','parameters','number')]:
        items = data[key][field]
        if not isinstance(items,list) or not items or any(not isinstance(i,dict) or not isinstance(i.get(ident),str) for i in items):
            raise ValueError(f'{FILES[key].name}: неверный список {field}')
        if len({i[ident] for i in items}) != len(items):
            raise ValueError(f'{FILES[key].name}: повторяющиеся {ident}')
    a = {i['code']: i['name'] for i in data['command_list']['commands']}
    b = {i['code']: i['name'] for i in data['command_format']['commands']}
    if a != b: raise ValueError('Коды или имена команд в двух справочниках не совпадают')
    if set(i['axis'] for i in data['devices']['devices']) != {'X','Y','Z','C'}:
        raise ValueError('Ожидаются оси X, Y, Z, C')
    for section in ('hardware','protocol_spec','encoding','timing','pc_connection','operation','logging'):
        if not isinstance(data['settings'][section],dict): raise ValueError(f'Некорректный раздел настроек: {section}')
    return data


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('MECHATROLINK-I | Diagnostic Panel v1.0 — OFFLINE')
        self.geometry('1200x780'); self.minsize(850, 600)
        self.data = {}; self.log_lines = []; self.log_view = None
        self.style = ttk.Style(self)
        if 'clam' in self.style.theme_names(): self.style.theme_use('clam')
        self.style.configure('Treeview', rowheight=27)
        self.style.configure('Axis.TLabelframe.Label', font=('TkDefaultFont', 12, 'bold'))
        self.style.configure('Heading.TLabel', font=('TkDefaultFont', 15, 'bold'))
        self.style.configure('Offline.TLabel', foreground='#92400e', font=('TkDefaultFont', 10, 'bold'))
        self.build()
        self.reload()

    def build(self):
        bar = ttk.Frame(self,padding=(12,9)); bar.pack(fill='x')
        ttk.Label(bar,text='MECHATROLINK-I   /   Диагностический пульт',style='Heading.TLabel').pack(side='left')
        ttk.Button(bar,text='Перечитать JSON',command=self.reload).pack(side='right')
        ttk.Label(bar,text='OFFLINE • передача отсутствует',style='Offline.TLabel').pack(side='right',padx=15)
        self.footer = tk.StringVar(value='Загрузка…')
        ttk.Label(self,textvariable=self.footer,padding=(12,6)).pack(side='bottom',fill='x')
        self.nb = ttk.Notebook(self); self.nb.pack(fill='both',expand=True,padx=12,pady=(0,8))
        self.tabs = {}
        for k, name in [('control','Пульт'),('commands','Команды'),('params','Параметры'),('monitor','Мониторинг'),('settings','Настройки'),('log','Журнал')]:
            f=ttk.Frame(self.nb,padding=10); self.nb.add(f,text=name); self.tabs[k]=f
        self.build_log()

    def log(self, msg):
        line=dt.datetime.now().strftime('%H:%M:%S')+'  '+msg
        self.log_lines.append(line)
        if self.log_view is not None:
            self.log_view.configure(state='normal'); self.log_view.insert('end',line+'\n'); self.log_view.see('end'); self.log_view.configure(state='disabled')

    def reload(self):
        try: new=load_project()
        except (OSError,ValueError,TypeError,KeyError) as e:
            self.log('Ошибка загрузки: '+str(e)); self.footer.set('Ошибка JSON; данные не обновлены')
            messagebox.showerror('Ошибка проекта',str(e),parent=self); return
        self.data=new
        for k, builder in [('control',self.build_control),('commands',self.build_commands),('params',self.build_parameters),('monitor',self.build_monitor),('settings',self.build_settings)]:
            for w in self.tabs[k].winfo_children(): w.destroy()
            builder()
        self.footer.set(f'OFFLINE  |  {len(FILES)} файлов  |  {ROOT}')
        self.log('Загружены 5 JSON-файлов; сверены коды и имена команд, список осей. Передача не реализована.')

    @staticmethod
    def tree(parent, cols, height=10):
        frame=ttk.Frame(parent); frame.pack(fill='both',expand=True)
        t=ttk.Treeview(frame,columns=[c[0] for c in cols],show='headings',height=height,selectmode='browse')
        for key,title,width in cols:
            t.heading(key,text=title); t.column(key,width=width,minwidth=55,stretch=key in ('desc','name','value'))
        sy=ttk.Scrollbar(frame,orient='vertical',command=t.yview); sx=ttk.Scrollbar(frame,orient='horizontal',command=t.xview)
        t.configure(yscrollcommand=sy.set,xscrollcommand=sx.set)
        t.grid(row=0,column=0,sticky='nsew'); sy.grid(row=0,column=1,sticky='ns'); sx.grid(row=1,column=0,sticky='ew')
        frame.rowconfigure(0,weight=1); frame.columnconfigure(0,weight=1)
        return t

    @staticmethod
    def text_area(parent,height=10):
        frame=ttk.Frame(parent); frame.pack(fill='both',expand=True)
        t=tk.Text(frame,height=height,wrap='word',font=('Consolas',10),state='disabled',padx=6,pady=5)
        s=ttk.Scrollbar(frame,command=t.yview); t.configure(yscrollcommand=s.set)
        s.pack(side='right',fill='y'); t.pack(fill='both',expand=True); return t

    @staticmethod
    def set_text(widget, value):
        widget.configure(state='normal'); widget.delete('1.0','end'); widget.insert('1.0',value); widget.configure(state='disabled')

    def build_control(self):
        p=self.tabs['control']; settings=self.data['settings']; spec=settings['protocol_spec']
        info=ttk.LabelFrame(p,text='Состояние интерфейса',padding=9); info.pack(fill='x')
        ttk.Label(info,text=f"Pico: {display(settings['pc_connection'].get('com_port'))}    |    Скорость шины по справочнику: {display(spec.get('bit_rate_bps'))} бит/с    |    TX: —    RX: —    CRC: —").pack(side='left')
        ttk.Button(info,text='Подключить',state='disabled').pack(side='right')
        grid=ttk.Frame(p); grid.pack(fill='x',pady=12)
        for i,d in enumerate(self.data['devices']['devices']):
            grid.columnconfigure(i,weight=1,uniform='axis')
            box=ttk.LabelFrame(grid,text='Ось '+d['axis'],style='Axis.TLabelframe',padding=9); box.grid(row=0,column=i,sticky='nsew',padx=4)
            ttk.Label(box,text=display(d.get('model')),font=('TkDefaultFont',10,'bold')).pack(anchor='w')
            ttk.Label(box,text='Адрес: '+display(d.get('address'))).pack(anchor='w')
            for s in ('LINK','SYNC','READY','SERVO','ALARM'):
                row=ttk.Frame(box); row.pack(fill='x',pady=2)
                cv=tk.Canvas(row,width=17,height=17,highlightthickness=0); cv.pack(side='left'); cv.create_oval(3,3,14,14,fill='#a0a0a0',outline='#777777')
                ttk.Label(row,text=s+'   —').pack(side='left')
            ttk.Separator(box).pack(fill='x',pady=6)
            for s in ('Позиция','Скорость','Момент'):
                ttk.Label(box,text=s+': —').pack(anchor='w')
            ttk.Button(box,text='Паспорт оси',command=lambda d=d: self.show_device(d)).pack(fill='x',pady=(8,0))
            ttk.Button(box,text='Справочник команд',command=lambda: self.nb.select(self.tabs['commands'])).pack(fill='x',pady=3)
        block=ttk.LabelFrame(p,text='Управление движением Z — этап 2 (не реализовано)',padding=10); block.pack(fill='x')
        for s in ('SERVO ON','SERVO OFF','HOLD','Z −','Z +'):
            ttk.Button(block,text=s,state='disabled').pack(side='left',padx=3)
        ttk.Label(p,text='Серые индикаторы и прочерки означают отсутствие данных, а не выключенный привод или нулевую координату.',wraplength=950).pack(anchor='w',pady=12)

    def show_device(self,d):
        w=tk.Toplevel(self); w.title('Паспорт оси '+d['axis']); w.geometry('650x520')
        p=ttk.Frame(w,padding=10); p.pack(fill='both',expand=True)
        self.set_text(self.text_area(p),pretty(d))

    def build_commands(self):
        p=self.tabs['commands']; bar=ttk.Frame(p); bar.pack(fill='x',pady=(0,6))
        ttk.Label(bar,text='Этап:').pack(side='left'); self.stage=tk.StringVar(value='Этап 1')
        stage=ttk.Combobox(bar,textvariable=self.stage,values=list(STAGES),state='readonly',width=22); stage.pack(side='left',padx=5)
        ttk.Label(bar,text='Поиск:').pack(side='left',padx=(10,0)); self.cmd_query=tk.StringVar(); ttk.Entry(bar,textvariable=self.cmd_query,width=25).pack(side='left',padx=5)
        ttk.Label(bar,text='Только просмотр').pack(side='right')
        pane=ttk.Panedwindow(p,orient='vertical'); pane.pack(fill='both',expand=True)
        top=ttk.Frame(pane); bottom=ttk.Frame(pane); pane.add(top,weight=2); pane.add(bottom,weight=3)
        self.ct=self.tree(top,[('code','HEX',75),('name','Команда',140),('desc','Назначение',365),('stage','Этап',70),('status','Формат',140),('support','Поддержка',95),('enabled','Разрешена в JSON',120)],7)
        self.cdetails=self.text_area(bottom,14)
        self.formats={r['code']:r for r in self.data['command_format']['commands']}
        self.commands={r['code']:r for r in self.data['command_list']['commands']}
        self.ct.bind('<<TreeviewSelect>>',self.command_detail)
        stage.bind('<<ComboboxSelected>>',lambda _:self.filter_commands()); self.cmd_query.trace_add('write',lambda *_:self.filter_commands())
        self.filter_commands()

    def filter_commands(self):
        self.ct.delete(*self.ct.get_children()); stage=STAGES[self.stage.get()]; q=self.cmd_query.get().strip().casefold()
        for code,c in self.commands.items():
            st=c.get('stage'); f=self.formats[code]
            if stage==-1 and c.get('supported') is not False: continue
            if stage not in (None,-1) and st!=stage: continue
            if q not in ' '.join(map(str,[code,c.get('name'),c.get('description_ru')])).casefold(): continue
            self.ct.insert('','end',iid=code,values=(code,c.get('name'),c.get('description_ru'),display(st),STATUS.get(f.get('format_status'),display(f.get('format_status'))),display(c.get('supported')),display(c.get('enabled'))))
        rows=self.ct.get_children()
        if rows: self.ct.selection_set(rows[0]); self.command_detail()
        else: self.set_text(self.cdetails,'Нет совпадений.')

    def command_detail(self,event=None):
        sel=self.ct.selection()
        if not sel: return
        code=sel[0]; c=self.commands[code]; f=self.formats[code]
        lines=[f"{code}  {c['name']} — {c.get('description_ru','')}", 'Источник: '+display(f.get('source_pages')), 'Формат прикладных данных; смещения от 0. Не готовый кадр.', '']
        for key,title in [('request','КОМАНДА'),('response','ОТВЕТ')]:
            layout=f.get(key); lines.append(title)
            if layout is None: lines.append('  Формат неизвестен (null).')
            else:
                lines.append('  Размер: '+display(layout.get('size_bytes'))+' байт')
                for field in layout.get('fields',[]):
                    lines.append(f"  +{display(field.get('offset'))}  [{display(field.get('size_bytes'))} Б] {field.get('name')}  |  {display(field.get('type'))}  |  {field.get('description_ru','')}")
                    if field.get('definition_ref'): lines.append('    Определение: '+field['definition_ref'])
                lines.append('  Неизвестные смещения: '+display(layout.get('unknown_offsets')))
            lines.append('')
        lines.extend(f.get('notes_ru',[])); lines.extend(['','Полная запись JSON (справочная):',pretty(f)])
        self.set_text(self.cdetails,'\n'.join(lines))

    def build_parameters(self):
        p=self.tabs['params']; bar=ttk.Frame(p); bar.pack(fill='x',pady=(0,6))
        self.param_query=tk.StringVar(); self.hide_reserved=tk.BooleanVar(value=False); self.axis=tk.StringVar(value='Z')
        ttk.Label(bar,text='Ось:').pack(side='left'); a=ttk.Combobox(bar,textvariable=self.axis,values=['X','Y','Z','C'],state='readonly',width=5); a.pack(side='left',padx=5)
        ttk.Label(bar,text='Поиск:').pack(side='left'); ttk.Entry(bar,textvariable=self.param_query,width=28).pack(side='left',padx=5)
        ttk.Checkbutton(bar,text='Скрыть резерв',variable=self.hide_reserved,command=self.filter_params).pack(side='left',padx=8)
        self.param_notice=ttk.Label(p,text='',wraplength=1000); self.param_notice.pack(fill='x',pady=(0,6))
        pane=ttk.Panedwindow(p,orient='vertical'); pane.pack(fill='both',expand=True)
        top=ttk.Frame(pane); bottom=ttk.Frame(pane); pane.add(top,weight=3); pane.add(bottom,weight=2)
        self.pt=self.tree(top,[('num','Номер',105),('desc','Описание',350),('size','Байт',65),('unit','Ед.',95),('factory','Заводское',110),('actual','Фактическое',110),('reserved','Резерв',75)],10)
        self.pdetails=self.text_area(bottom,9); self.params={r['number']:r for r in self.data['parameters']['parameters']}
        self.pt.bind('<<TreeviewSelect>>',self.param_detail); a.bind('<<ComboboxSelected>>',lambda _:self.filter_params()); self.param_query.trace_add('write',lambda *_:self.filter_params()); self.filter_params()

    def filter_params(self):
        model=next(d.get('model') for d in self.data['devices']['devices'] if d['axis']==self.axis.get())
        self.param_notice.configure(text=f"{self.axis.get()}: {display(model)}. Справочник {self.data['parameters'].get('documented_family','')}; соответствие VN не подтверждено. Фактических значений нет.")
        self.pt.delete(*self.pt.get_children()); q=self.param_query.get().casefold().strip()
        for n,r in self.params.items():
            if self.hide_reserved.get() and r.get('reserved'): continue
            if q not in (n+' '+r.get('description_ru','')+' '+str(r.get('parameter_number_hex',''))).casefold(): continue
            factory=r.get('factory_value_raw'); factory=r.get('factory_value_symbol') if factory is None else factory
            self.pt.insert('','end',iid=n,values=(n,r.get('description_ru'),display(r.get('size_bytes')),display(r.get('unit_raw')),display(factory),UNKNOWN,display(r.get('reserved'))))
        rows=self.pt.get_children()
        if rows: self.pt.selection_set(rows[0]); self.param_detail()
        else: self.set_text(self.pdetails,'Нет совпадений.')

    def param_detail(self,event=None):
        sel=self.pt.selection()
        if sel: self.set_text(self.pdetails,pretty(self.params[sel[0]]))

    def build_monitor(self):
        p=self.tabs['monitor']; ttk.Label(p,text='Справочник величин мониторинга. Данные не получены.',style='Offline.TLabel').pack(anchor='w',pady=(0,8))
        t=self.tree(p,[('code','Код',75),('name','Поле',100),('desc','Назначение',350),('unit','Единицы по JSON',155),('x','X',65),('y','Y',65),('z','Z',65),('c','C',65)],12)
        for r in self.data['command_format'].get('definitions',{}).get('monitor_types',{}).get('values',[]):
            t.insert('','end',values=(hex(r['code']),r['name'],r.get('description_ru'),display(r.get('unit')),UNKNOWN,UNKNOWN,UNKNOWN,UNKNOWN))

    def build_settings(self):
        p=self.tabs['settings']; ttk.Label(p,text='Настройки из JSON. В этой версии изменения выполняются в файле; затем «Перечитать JSON».',wraplength=950).pack(anchor='w',pady=(0,8))
        t=self.tree(p,[('name','Раздел / параметр',460),('value','Значение',550)],14)
        def walk(path,value):
            if isinstance(value,dict):
                for k,v in value.items(): walk(path+'.'+k if path else k,v)
            else: t.insert('','end',values=(path,display(value)))
        for k in ('hardware','protocol_spec','encoding','timing','pc_connection','operation','logging'): walk(k,self.data['settings'][k])
        ttk.Label(p,text='Кандидаты (candidates) — гипотезы, не подтверждённые настройки. null показан как —.',wraplength=950).pack(anchor='w',pady=6)

    def build_log(self):
        p=self.tabs['log']; row=ttk.Frame(p); row.pack(fill='x',pady=(0,6))
        ttk.Label(row,text='Локальный журнал приложения (не журнал обмена с приводами)').pack(side='left')
        ttk.Button(row,text='Сохранить журнал',command=self.save_log).pack(side='right')
        ttk.Button(row,text='Очистить',command=self.clear_log).pack(side='right',padx=5)
        self.log_view=self.text_area(p)

    def clear_log(self):
        self.log_lines.clear(); self.set_text(self.log_view,'')

    def save_log(self):
        name=filedialog.asksaveasfilename(parent=self,defaultextension='.txt',filetypes=[('Текст','*.txt')],initialfile='MECHATROLINK-I_gui_log.txt')
        if not name: return
        try: Path(name).write_text('\n'.join(self.log_lines)+'\n',encoding='utf-8')
        except OSError as e: messagebox.showerror('Ошибка записи',str(e),parent=self)
        else: self.log('Локальный журнал сохранён: '+name)


if __name__ == '__main__':
    App().mainloop()
