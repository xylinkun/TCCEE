/* Resource-only DLL: minimal entry point so the PE is a well-formed DLL. */
#include <windows.h>
BOOL WINAPI DllMainCRTStartup(HINSTANCE h, DWORD reason, LPVOID reserved) {
    (void)h; (void)reason; (void)reserved;
    return TRUE;
}
