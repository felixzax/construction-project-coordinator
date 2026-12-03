"""One live page per section, optionally hosted in an owned desktop window."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction,QKeySequence
from PySide6.QtWidgets import QDialog,QVBoxLayout,QLabel,QPushButton,QToolButton,QMenu,QWidget,QTabWidget
from .sidebar import label

class SectionWindow(QDialog):
 def __init__(self,owner,title):
  super().__init__(owner,Qt.Window|Qt.WindowMinMaxButtonsHint|Qt.WindowCloseButtonHint);self.owner=owner;self.section=title;self.resize(1100,760)
 def reject(self):self.close()
 def closeEvent(self,event):
  self.owner.dock_section(self.section,close_window=False);event.accept()

class WorkspaceWindowsUI:
 def __init__(self,*args,**kwargs):
  self.section_windows={};self.workspace_pages={};self.workspace_ready=False
  super().__init__(*args,**kwargs)
  self.workspace_pages={title:self.stack.widget(i) for i,title in enumerate(self.navigation)}
  self.jump_button=QToolButton(self);self.jump_button.setText('Jump to');self.jump_button.setPopupMode(QToolButton.InstantPopup)
  self.jump_menu=QMenu(self.jump_button);self.jump_menu.aboutToShow.connect(self.populate_jump_menu);self.jump_button.setMenu(self.jump_menu)
  self.project_controls.insertWidget(self.project_controls.indexOf(self.sections_button),self.jump_button)
  self.open_window_button=QToolButton(self);self.open_window_button.setText('Open section window');self.open_window_button.clicked.connect(lambda:self.detach_section(self.current));self.open_window_button.hide()
  self.project_controls.removeWidget(self.theme_button);controls=QVBoxLayout();controls.addWidget(self.theme_button)
  self.separate_windows=QToolButton(self);self.separate_windows.setCheckable(True);self.separate_windows.setToolButtonStyle(self.theme_button.toolButtonStyle());controls.addWidget(self.separate_windows);self.project_controls.addLayout(controls)
  self.separate_windows.toggled.connect(self.set_separate_windows)
  self.workspace_ready=True
  self.nav.itemClicked.connect(lambda item:self.detach_section(item.data(Qt.UserRole)) if self.separate_windows.isChecked() else None)
  enabled=self.appearance_settings.value('workspace/separate_windows',False,type=bool);self.separate_windows.setChecked(enabled);self.set_separate_windows(enabled)
  self.jump_action=QAction('Jump to section / tab',self);self.jump_action.setShortcut(QKeySequence('Ctrl+K'));self.jump_action.triggered.connect(self.show_jump_menu);self.addAction(self.jump_action)
 def set_separate_windows(self,enabled):
  self.separate_windows.setText('Switch to fixed window' if enabled else 'Switch to separate windows');self.open_window_button.setEnabled(enabled)
  self.separate_windows.setToolTip('Current workspace: '+('separate windows; click a sidebar section to open its window.' if enabled else 'fixed window; sections stay in the main area.')+' All windows share the selected project.')
  self.appearance_settings.setValue('workspace/separate_windows',bool(enabled));self.appearance_settings.sync()
  if not enabled:self.reset_workspace()
 def change_page(self,index):
  super().change_page(index)
  if self.workspace_ready and self.separate_windows.isChecked() and index>=0:self.detach_section(self.current)
 def populate_jump_menu(self):
  self.jump_menu.clear()
  for submenu in getattr(self,'jump_submenus',[]):submenu.deleteLater()
  self.jump_submenus=[]
  for title in ('Rebates & Incentives','Proposals'):
   if self.nav_item(title).isHidden():self.jump_menu.addAction('Show '+label(title),lambda checked=False,t=title:self.reveal_section(t))
  for i in range(self.nav.count()):
   item=self.nav.item(i)
   if item.isHidden():continue
   title=item.data(Qt.UserRole);self.jump_menu.addAction(label(title),lambda checked=False,t=title:self.jump_section(t))
  page=self.workspace_pages.get(self.current)
  if page:
   for tabs in page.findChildren(QTabWidget):
    name=label(self.current);ancestor=tabs.parentWidget()
    while ancestor:
     if isinstance(ancestor,QTabWidget):
      for i in range(ancestor.count()):
       if ancestor.widget(i).isAncestorOf(tabs):name=ancestor.tabText(i).replace('&&','&');break
      break
     ancestor=ancestor.parentWidget()
    submenu=QMenu('Tabs — '+name,self.jump_menu);self.jump_menu.addMenu(submenu);self.jump_submenus.append(submenu)
    for i in range(tabs.count()):
     submenu.addAction(tabs.tabText(i).replace('&&','&'),lambda checked=False,t=tabs,index=i:self.jump_tab(t,index))
  if self.section_windows:
   self.jump_menu.addSeparator();self.jump_menu.addAction('Return all sections to fixed window',lambda:self.separate_windows.setChecked(False))
 def show_jump_menu(self):
  self.populate_jump_menu();self.jump_menu.popup(self.jump_button.mapToGlobal(self.jump_button.rect().bottomLeft()))
 def reveal_section(self,title):
  self.restore_sidebar_section(title);self.jump_section(title)
 def jump_section(self,title):
  self.navigate(title)
  if title in self.section_windows:self.section_windows[title]['window'].showNormal();self.section_windows[title]['window'].raise_();self.section_windows[title]['window'].activateWindow()
 def jump_tab(self,tabs,index):
  # Reveal each containing tab as well as a nested destination.
  child=tabs;parent=tabs.parentWidget()
  while parent:
   if isinstance(parent,QTabWidget):
    for i in range(parent.count()):
     if parent.widget(i).isAncestorOf(tabs) or parent.widget(i)==tabs:parent.setCurrentIndex(i);break
   child=parent;parent=parent.parentWidget()
  tabs.setCurrentIndex(index);self.jump_section(self.current)
 def detach_section(self,title):
  if not self.workspace_ready or not self.separate_windows.isChecked():return
  if title in self.section_windows:self.jump_section(title);return
  page=self.workspace_pages[title];index=self.stack.indexOf(page);placeholder=QWidget();layout=QVBoxLayout(placeholder)
  layout.addWidget(QLabel(label(title)+' is open in a separate window. All section windows share the selected project.'))
  show=QPushButton('Show section window');show.clicked.connect(lambda:self.jump_section(title));layout.addWidget(show)
  dock=QPushButton('Return section here');dock.clicked.connect(lambda:self.dock_section(title));layout.addWidget(dock);layout.addStretch()
  self.stack.removeWidget(page);self.stack.insertWidget(index,placeholder)
  window=SectionWindow(self,title);body=QVBoxLayout(window);context=QLabel();context.setWordWrap(True);body.addWidget(context)
  dock=QPushButton('Return to fixed workspace');dock.clicked.connect(lambda:self.dock_section(title));body.addWidget(dock);body.addWidget(page)
  self.section_windows[title]=dict(window=window,page=page,placeholder=placeholder,context=context)
  self.stack.setCurrentIndex(self.navigation.index(self.current));self.update_section_window_context();window.show()
 def dock_section(self,title,close_window=True):
  info=self.section_windows.pop(title,None)
  if not info:return
  index=self.stack.indexOf(info['placeholder']);info['window'].layout().removeWidget(info['page']);self.stack.removeWidget(info['placeholder']);self.stack.insertWidget(index,info['page']);info['placeholder'].deleteLater()
  self.stack.setCurrentIndex(self.navigation.index(self.current))
  if close_window:info['window'].close()
  info['window'].deleteLater()
 def reset_workspace(self):
  for title in list(self.section_windows):self.dock_section(title)
 def update_section_window_context(self):
  for title,info in self.section_windows.items():
   project=self.project_filter.currentText();info['window'].setWindowTitle(label(title)+' — '+project+' — Construction Project Coordinator');info['context'].setText('Project workspace: '+project+' (shared with the main window)')
 def refresh(self,*args):
  super().refresh(*args)
  if self.workspace_ready:
   for title in list(self.section_windows):
    if self.nav_item(title).isHidden():self.dock_section(title)
   self.update_section_window_context()
 def apply_section_visibility(self):
  super().apply_section_visibility()
  if self.workspace_ready:
   for title in list(self.section_windows):
    if self.nav_item(title).isHidden():self.dock_section(title)
 def closeEvent(self,event):
  self.reset_workspace();super().closeEvent(event)
