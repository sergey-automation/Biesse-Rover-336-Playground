# Biesse Rover 336 XNC — диск и BIOS

## Ссылка на найденную тему

[BIESSE ROVER 336 XNC 1.2 SOFTWARE — CNCARENA Forum](https://en.cncarena.com/forum/thread/310574-biesse-rover-336-xnc-1-2-software/)

## Рабочие настройки BIOS

Для Innodisk 2.5" PATA SSD 1SR-P, модель `DRP25-08GD67AC1QB`, 8 GB:

```text
Primary IDE Master: User
Cylinders:           13587
Heads:               16
Write Precomp:       0
Sectors:             63
LBA Mode:            On
Fast PIO Mode:       3
1st Boot Device:     IDE-0
```

Эти настройки проверены: система QUOTE 4.62.11 успешно загрузилась с SSD.

BIOS показывает около `7013 MB`. Это соответствует `6687 MiB` из даташита: BIOS считает десятичные MB, а даташит фактически показывает двоичные MiB.

## Диск

- Innodisk 2.5" PATA SSD 1SR-P
- Модель: `DRP25-08GD67AC1QB`
- Интерфейс: PATA/IDE, 44-pin
- Геометрия из таблицы параметров: `13587 / 16 / 63`
- LBA: `13695696`

## Даташит

[Innodisk 2.5" PATA SSD 1SR-P](https://www.rosch-computer.de/file.jsp?aid=9730&sku=2.5+PATA+SSD+1SR-P)
