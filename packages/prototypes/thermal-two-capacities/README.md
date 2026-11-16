# esml-examples-thermal 0.2.0

可运行场景：两个热容经热阻交换热量。

```sh
esml simulate packages/prototypes/thermal-two-capacities/scenarios/two-capacities.esml \
  -L ~/esml-repos/esml-libraries
```

40 s 后 T1=325.008387 K、T2=324.991613 K，与解析解一致。
