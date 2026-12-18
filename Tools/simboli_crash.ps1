param([string]$Dll, [string[]]$Offsets)
Add-Type -TypeDefinition @"
using System; using System.Runtime.InteropServices; using System.Text;
public static class Sym {
  [DllImport("dbghelp.dll", SetLastError=true, CharSet=CharSet.Unicode)] public static extern bool SymInitializeW(IntPtr h, string path, bool invade);
  [DllImport("dbghelp.dll", SetLastError=true, CharSet=CharSet.Unicode)] public static extern ulong SymLoadModuleExW(IntPtr h, IntPtr f, string img, string mod, ulong bas, uint size, IntPtr data, uint flags);
  [DllImport("dbghelp.dll", SetLastError=true)] public static extern uint SymSetOptions(uint o);
  [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)] public struct SYMBOL_INFO { public uint SizeOfStruct; public uint TypeIndex; public ulong Reserved1; public ulong Reserved2; public uint Index; public uint Size; public ulong ModBase; public uint Flags; public ulong Value; public ulong Address; public uint Register; public uint Scope; public uint Tag; public uint NameLen; public uint MaxNameLen; [MarshalAs(UnmanagedType.ByValTStr, SizeConst=1024)] public string Name; }
  [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)] public struct IMAGEHLP_LINE64 { public uint SizeOfStruct; public IntPtr Key; public uint LineNumber; public IntPtr FileName; public ulong Address; }
  [DllImport("dbghelp.dll", SetLastError=true, CharSet=CharSet.Unicode)] public static extern bool SymFromAddrW(IntPtr h, ulong addr, out ulong disp, ref SYMBOL_INFO si);
  [DllImport("dbghelp.dll", SetLastError=true, CharSet=CharSet.Unicode)] public static extern bool SymGetLineFromAddrW64(IntPtr h, ulong addr, out uint disp, ref IMAGEHLP_LINE64 line);
}
"@
$h = [IntPtr]::new(12345)
[Sym]::SymSetOptions(0x2 -bor 0x10) | Out-Null
[Sym]::SymInitializeW($h, [IO.Path]::GetDirectoryName($Dll), $false) | Out-Null
$base = [Sym]::SymLoadModuleExW($h, [IntPtr]::Zero, $Dll, $null, 0x10000000, 0, [IntPtr]::Zero, 0)
foreach ($o in ($Offsets -join "," -split ",")) {
  $a = $base + [Convert]::ToUInt64($o, 16)
  $si = New-Object Sym+SYMBOL_INFO; $si.SizeOfStruct = 88; $si.MaxNameLen = 1024; $d = [uint64]0
  $ok = [Sym]::SymFromAddrW($h, $a, [ref]$d, [ref]$si)
  $ln = New-Object Sym+IMAGEHLP_LINE64; $ln.SizeOfStruct = [Runtime.InteropServices.Marshal]::SizeOf($ln); $ld = [uint32]0
  $lok = [Sym]::SymGetLineFromAddrW64($h, $a, [ref]$ld, [ref]$ln)
  $file = if ($lok) { [Runtime.InteropServices.Marshal]::PtrToStringUni($ln.FileName) + ":" + $ln.LineNumber } else { "" }
  "{0} -> {1} {2}" -f $o, $(if ($ok) { $si.Name } else { "?" }), $file
}

