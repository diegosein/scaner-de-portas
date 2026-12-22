import socket
import threading
import unittest

from scanner import escanear, ler_portas, testar_porta


class TestLerPortas(unittest.TestCase):
    def test_lista_e_faixa_sem_repetir(self):
        self.assertEqual(ler_portas("80,22,20-22"), [20, 21, 22, 80])

    def test_entradas_invalidas(self):
        for texto in ("0", "65536", "90-80", "abc", ""):
            with self.subTest(texto=texto), self.assertRaises(ValueError):
                ler_portas(texto)


class TestConexao(unittest.TestCase):
    def setUp(self):
        # Porta 0 faz o sistema operacional escolher uma porta livre.
        self.servidor = socket.create_server(("127.0.0.1", 0))
        self.porta = self.servidor.getsockname()[1]

    def tearDown(self):
        self.servidor.close()

    def test_porta_aberta_com_banner(self):
        def responder():
            cliente, _ = self.servidor.accept()
            with cliente:
                cliente.sendall(b"SSH-2.0-Teste\x1b\r\n")

        thread = threading.Thread(target=responder)
        thread.start()
        resultado = testar_porta("127.0.0.1", self.porta, 1)
        thread.join()
        self.assertEqual(resultado["estado"], "aberta")
        self.assertEqual(resultado["banner"], "SSH-2.0-Teste")

    def test_porta_fechada(self):
        self.servidor.close()
        resultado = escanear("127.0.0.1", [self.porta], timeout=1)[0]
        self.assertEqual(resultado["estado"], "fechada")


if __name__ == "__main__":
    unittest.main()
