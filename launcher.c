#define UNICODE
#include <windows.h>
#include <wchar.h>
int WINAPI WinMain(HINSTANCE a,HINSTANCE b,LPSTR c,int d){
 WCHAR folder[32768],app[32768],args[]=L"pythonw.exe -B main.py";
 DWORD n=GetModuleFileNameW(NULL,folder,32768);
 if(!n || n>32600) return 1;
 *wcsrchr(folder,L'\\')=0;
 wcscpy(app,folder);wcscat(app,L"\\runtime\\pythonw.exe");
 STARTUPINFOW si={0};si.cb=sizeof(si);
 PROCESS_INFORMATION pi={0};
 if(!CreateProcessW(app,args,NULL,NULL,FALSE,0,NULL,folder,&si,&pi)){
 MessageBoxW(NULL,L"Extract the complete ZIP before running llm2word.",L"llm2word",MB_ICONERROR);return 1;}
 CloseHandle(pi.hThread);CloseHandle(pi.hProcess);return 0;
}
