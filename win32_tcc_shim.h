/* Windows TinyCC shim: the SRWLOCK / CONDITION_VARIABLE declarations
   the bundled Windows TinyCC winapi headers do not carry.
   (Verified by grep over the whole tcc-0.9.27-win64-bin.zip: zero hits
   for SRWLOCK, CONDITION_VARIABLE, InitializeSRWLock and friends.)
   MinGW's windows.h declares all of these, so this file is TinyCC
   only and is never included on a MinGW build.

   Why it exists: the Roy prelude declares these itself (see the
   pthread adapter in roy.py), but sqlite3.c is a separate translation
   unit: SQLite's Windows mutex code uses SRWLOCK and calls
   InitializeSRWLock / AcquireSRWLockExclusive /
   TryAcquireSRWLockExclusive / ReleaseSRWLockExclusive, so no
   database program links under tcc.exe without these declarations.
   The driver passes this file with tcc's -include for TinyCC database
   builds only (see _sqlite_win_args in roy_llvm_gen.py).

   Shapes match the real ones: SRWLOCK and CONDITION_VARIABLE are one
   pointer wide, so {0} still works as PTHREAD_MUTEX_INITIALIZER.
   The file starts with #include <_mingw.h>: __stdcall is not a
   TCC keyword, it is a macro defined by _mingw.h (empty on Win64,
   where there is only one calling convention), so a bare __stdcall
   or WINAPI before any header is parsed as an identifier and fails,
   and even __attribute__((__stdcall__)) fails there. With _mingw.h
   included first, plain __stdcall works, exactly as TCC's own
   headers use it. The declarations are guarded by
   ROY_TCC_SRWLOCK_DECLARED, which the prelude also checks, so a
   program compiled with -include gets exactly one set of
   declarations, never two. */
#include <_mingw.h>

#ifndef ROY_TCC_SRWLOCK_DECLARED
#define ROY_TCC_SRWLOCK_DECLARED
typedef struct { void *Ptr; } SRWLOCK;
typedef struct { void *Ptr; } CONDITION_VARIABLE;
typedef SRWLOCK *PSRWLOCK;
typedef CONDITION_VARIABLE *PCONDITION_VARIABLE;
__declspec(dllimport) void __stdcall InitializeSRWLock(PSRWLOCK lpSRWLock);
__declspec(dllimport) void __stdcall AcquireSRWLockExclusive(PSRWLOCK lpSRWLock);
__declspec(dllimport) unsigned char __stdcall TryAcquireSRWLockExclusive(PSRWLOCK lpSRWLock);
__declspec(dllimport) void __stdcall ReleaseSRWLockExclusive(PSRWLOCK lpSRWLock);
__declspec(dllimport) void __stdcall InitializeConditionVariable(PCONDITION_VARIABLE lpConditionVariable);
__declspec(dllimport) int __stdcall SleepConditionVariableSRW(PCONDITION_VARIABLE lpConditionVariable, PSRWLOCK lpSRWLock, unsigned long dwMilliseconds, unsigned long Flags);
__declspec(dllimport) void __stdcall WakeConditionVariable(PCONDITION_VARIABLE lpConditionVariable);
/* Stage 10 B2: sqlite3.c's Windows syscall table also uses
   GetTickCount64, MultiByteToWideChar and WideCharToMultiByte, none
   of which TCC's winbase.h declares (it only has GetTickCount).
   The exports exist in kernel32.dll. */
__declspec(dllimport) unsigned long long __stdcall GetTickCount64(void);
__declspec(dllimport) int __stdcall MultiByteToWideChar(unsigned int CodePage, unsigned long dwFlags, const char *lpMultiByteStr, int cbMultiByte, unsigned short *lpWideCharStr, int cchWideChar);
__declspec(dllimport) int __stdcall WideCharToMultiByte(unsigned int CodePage, unsigned long dwFlags, const unsigned short *lpWideCharStr, int cchWideChar, char *lpMultiByteStr, int cbMultiByte, const char *lpDefaultChar, int *lpUsedDefaultChar);
/* Code-page constants for the two functions above; TCC's headers
   define none of them. Standard Win32 values. */
#define CP_ACP 0
#define CP_OEMCP 1
#define CP_UTF8 65001
/* Stage 10 B2: winnt.h declares __faststorefence (as MemoryBarrier)
   and UnsignedMultiplyHigh/__umulh, but no library in the TCC bundle
   implements them: both are MSVC compiler intrinsics. Provide static
   definitions so sqlite3.c links. __faststorefence emits a real
   sfence (TCC accepts the GCC-style asm, verified). __umulh returns
   the high 64 bits of a 64x64 multiply, using the same 32-bit-halves
   algorithm as sqlite3.c's own portable fallback. static, so the
   -include in both out.c and sqlite3.c cannot clash at link time;
   winnt.h later declares both without static, which keeps the
   internal linkage from this first declaration. */
static void __faststorefence(void) { __asm__ volatile("sfence" ::: "memory"); }
static unsigned long long __umulh(unsigned long long a, unsigned long long b){
  unsigned long long a0 = (unsigned int)a;
  unsigned long long a1 = a >> 32;
  unsigned long long b0 = (unsigned int)b;
  unsigned long long b1 = b >> 32;
  unsigned long long a0b0 = a0 * b0;
  unsigned long long a1b1 = a1 * b1;
  unsigned long long a0b1 = a0 * b1;
  unsigned long long a1b0 = a1 * b0;
  unsigned long long t = (a0b0 >> 32) + (unsigned int)a0b1 + (unsigned int)a1b0;
  return a1b1 + (a0b1 >> 32) + (a1b0 >> 32) + (t >> 32);
}
#endif
