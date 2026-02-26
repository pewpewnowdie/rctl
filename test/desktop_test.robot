*** Settings ***
Library    RPA.Desktop

*** Test Cases ***
Open Notepad
    Open Application    notepad.exe
    Type Text    Hello from Robot Framework!
    Sleep    2s
    Close Application