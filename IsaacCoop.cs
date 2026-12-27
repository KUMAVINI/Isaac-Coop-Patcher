using System;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;

class IsaacCoop
{
    const string Mod = @"mods\coop_enhanced_3711103859\CoopEnhanced\CoopTreasure\main.lua";
    const string Header = "function CoopTreasure.GetRoomTypeData(room_type)";
    const string Guard = "\r\n\tlocal silver = CoopTreasure.RoomTypes.SilverRoom" +
        "\r\n\tif silver and room_type == silver.Type and silver.Function() then return 'SilverRoom', silver end";
    const string Backup = ".isaaccoop.orig";

    static byte[] Enable(byte[] data)
    {
        // shortcut: one tested Steam build, validate new offsets before adding another.
        if (data.Length != 9581064 || BitConverter.ToString(data, 0x148, 12) != "50-45-00-00-4C-01-06-00-D5-00-2E-6B")
            throw new Exception("지원하지 않는 게임 빌드입니다.");
        const int start = 5403081;
        const string prefix = "8B-0D-DC-41-CA-00-8B-81-F4-AB-04-00-83-E8-02-";
        const string suffix = "-32-C0-8B-4D-F4-64-89-0D-00-00-00-00-59-5E-8B-E5-5D-C3";
        string code = BitConverter.ToString(data, start, 45);
        if (code == prefix + "90-90-83-E8-01-90-90-83-E8-01-90-90" + suffix) return data;
        if (code != prefix + "74-2A-83-E8-01-74-1E-83-E8-01-74-12" + suffix)
            throw new Exception("게임 코드가 예상과 다릅니다.");
        foreach (int i in new[] {15, 20, 25}) data[start+i] = data[start+i+1] = 0x90;
        return data;
    }

    static byte[] LegacyFix(byte[] data)
    {
        string lua = Encoding.UTF8.GetString(data);
        string original = lua.Replace(Header + Guard, Header);
        using (var sha = SHA256.Create())
            if (!Encoding.UTF8.GetBytes(lua).SequenceEqual(data) ||
                BitConverter.ToString(sha.ComputeHash(Encoding.UTF8.GetBytes(original))).Replace("-", "") !=
                "563ABFF7327D10AADAE399E8BFA5E3D4132DC62A8F1BF41424202FB34A2367B9")
                throw new Exception("지원하지 않는 Co-op Enhanced 버전입니다.");
        return Encoding.UTF8.GetBytes(original.Replace(Header, Header + Guard));
    }

    static byte[] Plan(string path, Func<byte[],byte[]> patch, bool restore)
    {
        string backup = path + Backup;
        if (restore && !File.Exists(backup)) return null;
        byte[] current = File.ReadAllBytes(path);
        if (File.Exists(backup))
        {
            byte[] saved = File.ReadAllBytes(backup);
            if (!patch((byte[])saved.Clone()).SequenceEqual(current))
                throw new Exception("백업과 현재 파일이 맞지 않습니다. 업데이트 여부를 확인하세요.\n" + path);
            return restore ? saved : null;
        }
        byte[] next = patch((byte[])current.Clone());
        return next.SequenceEqual(current) ? null : next;
    }

    static void Write(string path, byte[] next, bool restore)
    {
        if (next == null) return;
        string temp = path + Guid.NewGuid().ToString("N");
        try
        {
            File.WriteAllBytes(temp, next);
            File.Replace(temp, path, restore ? null : path + Backup);
            if (restore) File.Delete(path + Backup);
        }
        finally { File.Delete(temp); }
    }

    static string Run(string exe, string action)
    {
        if (!Path.GetFileName(exe).Equals("isaac-ng.exe", StringComparison.OrdinalIgnoreCase) || !File.Exists(exe))
            throw new Exception("isaac-ng.exe를 선택하세요.");
        bool restore = action == "restore";
        if (action != "check" && Process.GetProcessesByName("isaac-ng").Length != 0) throw new Exception("게임을 먼저 종료하세요.");
        string mod = Path.Combine(Path.GetDirectoryName(exe), Mod);
        bool found = File.Exists(mod);
        if (!found && Directory.Exists(Path.Combine(Path.GetDirectoryName(exe), @"mods\coop_enhanced_3711103859")))
            throw new Exception("Co-op Enhanced 설치 상태를 확인하세요.");
        var game = Plan(exe, Enable, restore);
        // Older releases patched the Workshop copy in place. Only restore it from a verified backup.
        var legacy = Plan(mod, LegacyFix, true);
        if (found && !restore) LegacyFix(File.ReadAllBytes(mod));
        string dir = Path.Combine(Path.GetDirectoryName(exe), @"mods\isaac_coop_silver");
        string entry = Path.Combine(dir, "main.lua");
        bool installed = File.Exists(entry);
        byte[] script;
        using (var stream = typeof(IsaacCoop).Assembly.GetManifestResourceStream("silver.lua"))
        using (var reader = new BinaryReader(stream))
            script = reader.ReadBytes((int)stream.Length);
        if (installed && !File.ReadAllBytes(entry).SequenceEqual(script))
            throw new Exception("Isaac Coop Silver Room 파일이 변경되어 작업을 중단했습니다.");
        if (!restore && found && File.Exists(Path.Combine(dir, "disable.it")))
            throw new Exception("게임의 모드 메뉴에서 Isaac Coop Silver Room을 활성화하세요.");
        bool changeScript = restore ? installed : found && !installed;
        bool changed = game != null || changeScript || legacy != null;
        if (action == "check") return changed ? "패치 필요" : "적용 완료";
        if (!changed) return restore ? "복원할 백업이 없습니다." : "이미 전체 패치가 적용되었습니다.";
        if (changeScript && !restore)
        {
            Directory.CreateDirectory(dir);
            using (var file = new FileStream(entry, FileMode.CreateNew, FileAccess.Write))
                file.Write(script, 0, script.Length);
        }
        Write(mod, legacy, true);
        if (changeScript && restore)
        {
            File.Delete(entry);
            if (!Directory.EnumerateFileSystemEntries(dir).Any()) Directory.Delete(dir);
        }
        Write(exe, game, restore);
        return restore ? "백업을 복원했습니다." : "전체 패치를 적용했습니다.";
    }

    static int Main(string[] args)
    {
        Console.OutputEncoding = new UTF8Encoding(false);
        if (args.Length != 2 || !new[] {"check", "apply", "restore"}.Contains(args[0])) return 2;
        try
        {
            Console.WriteLine(Run(Path.GetFullPath(args[1]), args[0]));
            return 0;
        }
        catch (Exception e)
        {
            Console.WriteLine(e.Message);
            return 1;
        }
    }
}
