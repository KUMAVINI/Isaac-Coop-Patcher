import pathlib, shutil, sys, tempfile, subprocess
from lupa.lua53 import LuaRuntime
from gui import QApplication, Window, find_game
app = QApplication([])

src = pathlib.Path(sys.argv[1]).resolve()
mod = pathlib.Path('mods/coop_enhanced_3711103859/CoopEnhanced/CoopTreasure/main.lua')
with tempfile.TemporaryDirectory() as tmp:
    steam = pathlib.Path(tmp)
    apps = steam / "steamapps"
    apps.mkdir()
    assert find_game([steam]) is None
    other = steam / "library 2"
    (apps / "libraryfolders.vdf").write_text('"path" "' + str(other).replace(chr(92),chr(92)*2) + '"', encoding="utf8")
    root = other / "steamapps/common/Custom Isaac"
    game = root / 'isaac-ng.exe'
    lua = root / mod
    lua.parent.mkdir(parents=True)
    backup = (src / mod).with_suffix(".lua.isaaccoop.orig")
    shutil.copyfile(backup if backup.exists() else src / mod, lua)
    original = lua.read_bytes()
    data = bytearray((src / game.name).read_bytes())
    # Exercise the unpatched branch even when the reference PC already allows mods.
    for i, jump in zip((5403096,5403101,5403106), (42,30,18)):
        data[i:i+2] = bytes([116,jump])
    game.write_bytes(data)
    (other / "steamapps/appmanifest_250900.acf").write_text('"installdir" "Custom Isaac"')
    assert find_game([steam]) == game
    window = Window()
    assert not window.windowIcon().pixmap(32, 32).isNull()
    window.refresh(None)
    assert not window.apply.isEnabled()
    window.refresh(game)
    assert window.state.text() == "패치 필요"
    assert window.apply.isEnabled() and not window.restore.isEnabled()
    def run(restore=False, fail=False):
        result = subprocess.run(['./core.exe','restore' if restore else 'apply',game],capture_output=True)
        assert bool(result.returncode) == fail, result.stdout.decode()
    lua.write_bytes(original+b' ')
    run(fail=True)
    assert game.read_bytes() == data
    lua.write_bytes(original)
    run()
    run()
    window.refresh(game)
    assert window.state.text() == "적용 완료"
    assert not window.apply.isEnabled() and window.restore.isEnabled()
    patched = game.read_bytes()
    assert [i for i,(x,y) in enumerate(zip(data,patched)) if x!=y] == [5403096,5403097,5403101,5403102,5403106,5403107]
    code = lua.read_text(encoding='utf-8-sig')
    runtime = LuaRuntime()
    runtime.compile(code)
    start = code.index('function CoopTreasure.GetRoomTypeData')
    lookup = code[start:code.index('\nend',start)+4]
    runtime.execute("""
        CoopTreasure={RoomTypes={TreasureRoom={Type=4}, SilverRoom={Type=4, Function=function() return silver end}, BossRoom={Type=5}}}
    """ + lookup + """
        local normal=pairs
        for _,first in ipairs({'TreasureRoom','SilverRoom'}) do
            pairs=function(t) return next,{[first]=t[first]},nil end
            silver=true
            assert(CoopTreasure.GetRoomTypeData(4)=='SilverRoom')
        end
    
        pairs=normal
        silver=false
        assert(CoopTreasure.GetRoomTypeData(4)=='TreasureRoom')
        assert(CoopTreasure.GetRoomTypeData(5)=='BossRoom')
    """)
    game.write_bytes(patched+b' ')
    run(restore=True,fail=True)
    assert game.read_bytes()==patched+b' '
    game.write_bytes(patched)
    run(restore=True)
    assert game.read_bytes()==data and lua.read_bytes()==original
    lua.unlink()
    shutil.rmtree(root / 'mods')
    game.write_bytes(b'unsupported')
    run(fail=True)
    assert game.read_bytes()==b'unsupported'
    game.write_bytes(data)
    run()
    assert game.read_bytes()==patched
    run(restore=True)
    lua.parent.mkdir(parents=True)
    lua.write_bytes(original)
    game.write_bytes((src / game.name).read_bytes())
    run()
    run(restore=True)
    assert game.read_bytes()==(src / game.name).read_bytes()
    print('PASS')
