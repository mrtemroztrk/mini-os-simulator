"""
File System (Çekirdek)
------------------------
Gerçek dosya sistemlerinin temel mantığı: dosyalar ve dizinler bir
AĞAÇ (tree) yapısı oluşturur. Her dizin, içinde başka dizinler veya
dosyalar barındırabilir (children).

Tasarım kararı: tek bir "FileSystemNode" class'ı ile hem dosyayı hem
dizini temsil ediyoruz (is_directory bayrağıyla ayırıyoruz). Bunun
yerine iki ayrı class da yazılabilirdi ama tree gezme (traversal) kodu
o zaman ikiye bölünürdü - tek class daha temiz.

Path çözümleme mantığı:
  "/home/user/file.txt" -> ["home", "user", "file.txt"]
  root'tan başlayıp her parçada bir alt seviyeye iniyoruz.
"""


class FileSystemNode:
    def __init__(self, name, is_directory):
        self.name = name
        self.is_directory = is_directory
        self.children = {} if is_directory else None  # sadece dizinde var
        self.content = "" if not is_directory else None  # sadece dosyada var

    def __repr__(self):
        kind = "DIR" if self.is_directory else "FILE"
        return f"<{kind} {self.name}>"


class FileSystemError(Exception):
    pass


class FileSystem:
    def __init__(self):
        self.root = FileSystemNode("/", is_directory=True)

    def _split_path(self, path):
        """'/home/user/file.txt' -> ['home', 'user', 'file.txt']
        Baştaki/sondaki '/' karakterlerini temizleyip parçalara ayırır."""
        parts = [p for p in path.strip("/").split("/") if p]
        return parts

    def _resolve_parent(self, path):
        """Path'in son parçası HARİÇ, ona kadar olan dizini bulur.
        Örnek: '/home/user/file.txt' için 'home/user' dizinini bulur,
        ('user' node'u, 'file.txt' ismi) döner."""
        parts = self._split_path(path)
        if not parts:
            raise FileSystemError("Geçersiz path (boş)")

        current = self.root
        for part in parts[:-1]:
            if part not in current.children:
                raise FileSystemError(f"'{part}' dizini bulunamadı (path: {path})")
            current = current.children[part]
            if not current.is_directory:
                raise FileSystemError(f"'{part}' bir dosya, dizin değil (path: {path})")

        return current, parts[-1]

    def create_directory(self, path):
        parent, name = self._resolve_parent(path)
        if name in parent.children:
            raise FileSystemError(f"'{name}' zaten var: {path}")
        parent.children[name] = FileSystemNode(name, is_directory=True)
        return parent.children[name]

    def create_file(self, path, content=""):
        parent, name = self._resolve_parent(path)
        if name in parent.children:
            raise FileSystemError(f"'{name}' zaten var: {path}")
        node = FileSystemNode(name, is_directory=False)
        node.content = content
        parent.children[name] = node
        return node

    def delete(self, path):
        parent, name = self._resolve_parent(path)
        if name not in parent.children:
            raise FileSystemError(f"'{name}' bulunamadı: {path}")
        del parent.children[name]

    def lookup(self, path):
        """Bir path'in tam olarak hangi node'a karşılık geldiğini bulur."""
        parts = self._split_path(path)
        current = self.root
        for part in parts:
            if not current.is_directory or part not in current.children:
                raise FileSystemError(f"'{path}' bulunamadı")
            current = current.children[part]
        return current

    def print_tree(self, node=None, indent=0):
        if node is None:
            node = self.root
            print(node.name)
        for child_name in sorted(node.children.keys()):
            child = node.children[child_name]
            marker = "[D]" if child.is_directory else "[F]"
            print("  " * (indent + 1) + f"{marker} {child_name}")
            if child.is_directory:
                self.print_tree(child, indent + 1)


if __name__ == "__main__":
    fs = FileSystem()
    fs.create_directory("/home")
    fs.create_directory("/home/user")
    fs.create_file("/home/user/notes.txt", content="merhaba dunya")
    fs.create_file("/home/user/todo.txt", content="proje teslim et")
    fs.create_directory("/home/user/projects")
    fs.create_file("/home/user/projects/main.py", content="print('ok')")

    print("Dosya sistemi ağacı:")
    fs.print_tree()

    print("\nLookup testi (/home/user/notes.txt):")
    node = fs.lookup("/home/user/notes.txt")
    print(f"  Bulundu: {node}, içerik: '{node.content}'")

    print("\nDosya silme testi (todo.txt):")
    fs.delete("/home/user/todo.txt")
    print("  Silindi. Ağaç güncel hali:")
    fs.print_tree()

    print("\nSilinen dosyaya lookup denemesi (hata bekleniyor):")
    try:
        fs.lookup("/home/user/todo.txt")
    except FileSystemError as e:
        print("  Hata yakalandı (doğru davranış):", e)  