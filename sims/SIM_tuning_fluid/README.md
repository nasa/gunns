# Tuning Fluid Tutorial
<ins>Note: This turotial assume you have already cloned and built Trick and have a basic understanding of trick sim objects.</ins>

The purpose of this tutorial is for the user (i.e. you) to walkthrough various fluid tuning techniques using an applicable GUNNS link. This tutorial is split up into the following phases<br>
- Phase 1 - Tuning Fluid Conductors
    - Part a - Tune several in series [GunnsFluidConductor](https://github.com/nasa/gunns/wiki/GunnsFluidConductor)
- Phase 2 - Tuning Pressure-Sensitive Valves
    - Part a - Tune two in series (i.e. Two Stage Regulator) [GunnsFluidRegulatorValve](https://github.com/nasa/gunns/wiki/GunnsFluidRegulatorValve)
    - Part b - Tune a single [GunnsFluidCheckValve](https://github.com/nasa/gunns/wiki/GunnsFluidCheckValve)
    - Part c - Tune a single [GunnsFluidReliefValve](https://github.com/nasa/gunns/wiki/GunnsFluidReliefValve)
- Phase 3 - Tuning Pumps & Fans
    - Part a - Tune a single [GunnsGasFan](https://github.com/nasa/gunns/wiki/GunnsGasFan)
    - Part b - Tune two [GunnsGasFan](https://github.com/nasa/gunns/wiki/GunnsGasFan) in parallel
- Phase 4 - Tuning Thermal
    - Part a - Tune a single [GunnsFluidCondensingHxSeparator](https://github.com/nasa/gunns/wiki/GunnsFluidCondensingHxSeparator)
    - Part b - Tune a single [GunnsFluidValve](https://github.com/nasa/gunns/wiki/GunnsFluidValve)

As you complete each phase, you will get closer to completing a generic Environmental Control and Life Support Subsystem (ECLSS). If you immediately want to learn how to implement a specific tuning technique, you may skip to that specific phase.<br>
Before proceeding further it would be useful to briefly read these sections on general tuning advice
- [Intro Course 6.3: Tuning](https://github.com/nasa/gunns/wiki/Intro_Course_6_3)
- [Intro Course 6.4: Tuning Iteration](https://github.com/nasa/gunns/wiki/Intro_Course_6_4)
- [Fluid Aspect Course 5.1: Overview of Tuning](https://github.com/nasa/gunns/wiki/Fluid_Aspect_Course_5_1)
- [Fluid Aspect Course 5.2: Reducing the Variables](https://github.com/nasa/gunns/wiki/Fluid_Aspect_Course_5_2)

and this section on [Link Dynamic Node Mapping](https://github.com/nasa/gunns/wiki/Link_Dynamic_Node_Mapping).

## <ins>Phase 1 - Tuning Fluid Conductors</ins>
For background information review this section, [Fluid Aspect Course 5.3: Tuning Conductors](https://github.com/nasa/gunns/wiki/Fluid_Aspect_Course_5_3).<br>
The goal of this phase is to walkthrough how to tune the mass flow rate of any GUNNS link that inherits from the GunnsFluidConductor class using the 'auto tune' feature.
### <ins>Part A - Tune several in series [GunnsFluidConductor](https://github.com/nasa/gunns/wiki/GunnsFluidConductor)</ins>

#### **Step 1 -Simulation Setup**
- First, Verify you are only using the `/Phase1_PartA_Incomplete/GenericEclssPcsFluid.xml` GUNNS fluid drawing in the following files:
    - `sims/SIM_tuning_fluid/S_gunnsdraw_buildtime.mk`
    - `sims/S_modules/VehicleSubsystems.sm`
        - Verify this contains only the "pcsFluid" object.
- Second, go to the sim directory, `cd $GUNNS_HOME/sims/SIM_tuning_fluid/`
- Third, build the sim, `trick-CP`
- Fourth, run the sim, `./S_main_Linux_8.5_x86_64.exe RUN_phase1_partA/input.py`
- Terminate sim using the Trick panel and close Trick View.

#### **Step 2 - Removing External Effects**
- First, use draw.io to open `/Phase1_PartA_Incomplete/GenericEclssPcsFluid.xml`, you should see this GUNNS fluid drawing, ![v](images/Phase1_PartA/Phase1_PartA_GenericEclssPcsFluid_Incomplete_GUNNS_Drawing.png)
- Second, go through this checklist to remove all external effects that may interfere with our tuning.
    - $\color{red}{\text{Does this drawing have any aspect (i.e. fluid, electric, thermal) interfaces via simbus?}}$ <br>None! There are no icds needed for this part of the tutorial.
    - $\color{red}{\text{Are all thermal and mixture effects turned off?}}$<br>    Yes! We maintain a constant and controlled temperature by zeroing heat transfer coeeficients. We turn off mixture effects by maintaining the same constituents throughout the lifetime of the sim. As a sanity check, do the following:
        - Verify thermal effects for O2ManualIsolationVlv and O2LineIsolationVlv are turned off by zeroing the following variables
            - thermalLength
            - thermalDiameter
            - surfaceRoughness
        - Verify thermal effects for O2Tank are turned off by zeroing the following variables
            - surfaceArea
            - shellRadius
            - biasHeatFlux
        - Verify the initial fluid state temperature is the same for all nodes and capacitive links (i.e. O2Tank, vol0, vol1). This ensures there is no thermal difference across different nodes. Because we only have one fluid state, fluidO2Tank, we by default have the same temperature across the system.
        - Verify the initial fluid state constituents are the same for all nodes and capacitive links. Because we only have one fluid state, fluidO2Tank, we by default have the same constituents across the system. Our fluid is made up of only one constituent, GUNNS_O2_REAL_GAS. The reason our Oxygen non-ideal gas has mass fraction of 1.0 is because it makes up 100% of our fluid.
    - $\color{red}{\text{Are all centrifugal fans/pumps replaced with GunnsFluidPotential?}}$<br>This does not apply to the current drawing because we do not have any fans.
    - $\color{red}{\text{Are all valve positions locked to fully open?}}$<br>No. Locking valves to fully open is typically only needed when tuning pressure sensitive valves (i.e. Phase 2). For now it is enough for you to verify that the position is set to 1.0 (i.e. fully open) for the O2ManualIsolationVlv and O2LineIsolationVlv.

#### **Step 3 - Decide on Desired Mass Flow Rate and Desired Presure Drops**
<!-- - To recap, heres what we currently have
    - $T_{\text{initial}} = 293.15\text{K} = 68\text{F}$
    - $P_{\text{initial}} = 13789.52\text{kPa} = 2000\text{psi} $ -->
- We will choose a desired mass flow rate of 0.0025kg/sec through both fluid conductors.
- We also need to decide on the desired pressure drops, so that we know what pressure value to constrain each node to. For example, this picture below shows a desired pressure drop of 2.5 psi from node1 to node2. Also a desired pressure drop of 7.5 psi from node2 to node0. 
![v](images/Phase1_PartA/Phase1_PartA_GenericEclssPcsFluid_Incomplete_GUNNS_Drawing_ExpectedValues.png)

#### **Step 4 - Reduce to one Fluid Conductor**
- We know our desired net pressure drop from node1 to node0 is 10 psi with the same mass flowrate through both conductors. Therefore, we will reduce our two in series fluid conductors to one equivalent fluid conductor. The conductance, $G_{Eq}$, of this one equivalent fluid conductor will be given to us automatically after we tune it to our desired mass flowrate of 0.0025kg/sec.


<!-- Therefore, the only unknown variables we have left are the conductances of our two fluid conductors.
However, the conductances of both conductors is uknown.

will reduce our two in series fluid conductors to one equivalent fluid conductor.  -->

<!-- Rather than tuning the O2ManualIsolationVlv and O2LineIsolationVlv independently, we will save time by tuning their combined effect as one equivalent fluid conductor. As you may have noticed, the pressure drop across O2ManualIsolationVlv is $1/4$ of the pressure drop across the O2LineIsolationVlv. In other words we will reduce our two in series fluid conductors to one fluid conductor and tune just that one fluid conductor. Mathematically this looks like the following -->

#### **Step 5 - Constrain Pressure at Nodes, then Tune Mass FlowRate**
- This network shown below contains spare GUNNS links for testing. For now, all we really care about are the two spare potentials.
<p align="center">
  <img src="images/Phase1_PartA/Phase1_PartA_GenericEclssPcsFluid_Incomplete_GUNNS_Drawing_TuningSection.png" alt="v" width="450">
</p>

- First, run the sim, `./S_main_Linux_8.5_x86_64.exe RUN_phase1_partA/input.py`
- Second, via trick view, constrain the pressure at node1 with sparePotential1 
    - Set mSourcePressure of sparePotential1 to our desired $P_{node1}$
    - Set mUserPortSelect of sparePotential1 to 1, indicating your intention to move port 1 of sparePotential1.
    - Set mUserPortSelectNode of sparePotential1 to 1, indicating your intention to move your previosuly selected port to node1.
    - Set mUserPortSelectControl of sparePotential1 to GunnsBasicLink::EXECUTE
- Third, via trick view, constrain the pressure at node2 with sparePotential2
    - Set mSourcePressure of sparePotential2 to our desired $P_{node0}$
    - Set mUserPortSelect of sparePotential2 to 1, indicating your intention to move port 1 of sparePotential2.
    - Set mUserPortSelectNode of sparePotential2 to 1, indicating your intention to move your previosuly selected port to node2.
    - Set mUserPortSelectControl of sparePotential2 to GunnsBasicLink::EXECUTE
    - By now, you should see O2ManualIsolationVlv have a mPotentialDrop value of $\approx 68.93\text{kPa} \approx 10\text{psi}$
<p align="center">
  <img src="images/Phase1_PartA/Phase1_PartA_GenericEclssPcsFluid_Incomplete_GUNNS_Drawing_BEFORE_TuningO2ManualIsolationVlv10psi.png" alt="v" width="800">
</p>

- Fourth, tune the mass flow rate to 0.0025kg/s
    - Set mTuneMassFlow of O2ManualIsolationVlv to 0.0025
    - Set mTuneMassFlow ot O2ManualIsolationVlv to GunnsFluidUtils::MASS
    - By now you should see O2ManualIsolationVlv have a mFlowRate value of 0.0025kg/s and the mMaxConductivity automatically changed.
<p align="center">
  <img src="images/Phase1_PartA/Phase1_PartA_GenericEclssPcsFluid_Incomplete_GUNNS_Drawing_AFTER_TuningO2ManualIsolationVlv10psi.png" alt="v" width="800">
</p>

- Terminate sim using the Trick panel and close Trick View.

#### **Step 6 - Expand Back to Two Fluid Conductors**
- Now that we know our $G_{Eq} \approx 6.791E^{-7}\text{m}^2$, we may solve for our two uknown conductances, $G_{\text{O2ManualIsolationVlv}}$ and $G_{\text{O2LineIsolationVlv}}$. 
- First, put $G_{\text{O2ManualIsolationVlv}}$ in terms of $G_{\text{O2LineIsolationVlv}}$.
$$
\begin{aligned}
        &\text{Recall the GunnsFluidConductor flow equation} \\
\dot{m} &= G \sqrt{\Delta P \rho_{avg}} \\
        &\text{Same mass flow rate through both fluid conductors} \\
\dot{m}_{\text{O2ManualIsolationVlv}} &= \dot{m}_{\text{O2LineIsolationVlv}} \\ 
        &\text{Approximately equal average density for both fluid conductors} \\
G_{\text{O2ManualIsolationVlv}} \sqrt{\Delta P_{\text{O2ManualIsolationVlv}}}  &= G_{\text{O2LineIsolationVlv}} \sqrt{\Delta P_{\text{O2LineIsolationVlv}}} \\
        &\text{Substitute values} \\
G_{\text{O2ManualIsolationVlv}} \sqrt{2.5}  &= G_{\text{O2LineIsolationVlv}} \sqrt{{7.5}} \\
        &\text{Simplify} \\
G_{\text{O2ManualIsolationVlv}} &= G_{\text{O2LineIsolationVlv}} \sqrt{{3}} \\
G_{\text{O2ManualIsolationVlv}} &= 1.732 G_{\text{O2LineIsolationVlv}} \\
\end{aligned}
$$

- Second, lets solve for $G_{\text{O2LineIsolationVlv}}$ in terms of $G_{Eq}$.
$$
\begin{aligned}
        &\text{Recall the in series conductance equation} \\
G_{Eq} &= \frac{1}{\sqrt{\frac{1}{G_{\text{O2ManualIsolationVlv}}^2} + \frac{1}{G_\text{O2LineIsolationVlv}^2}}} \\
        &\text{Create like terms on right side} \\
G_{Eq} &= \frac{1}{\sqrt{\frac{1}{\left(1.732G_{\text{O2LineIsolationVlv}}\right)^2} + \frac{1}{G_\text{O2LineIsolationVlv}^2}}} \\
        &\text{Simplify} \\
G_{\text{O2LineIsolationVlv}} &= \frac{1}{0.866}G_{Eq} \\
        &\text{Substitute values} \\
G_{\text{O2LineIsolationVlv}} &= \frac{6.791E^{-7}\text{m}^2}{0.866} \\
G_{\text{O2LineIsolationVlv}} &\approx 7.842E^{-7}\text{m}^2 \\
\end{aligned}
$$

- Third, lets solve for $G_{\text{O2ManualIsolationVlv}}$.
$$
\begin{aligned}
        &\text{Recall our previous equation} \\
G_{\text{O2ManualIsolationVlv}} &= 1.732 G_{\text{O2LineIsolationVlv}} \\
        &\text{Substitute values} \\
G_{\text{O2ManualIsolationVlv}} &= (1.732)(7.842E^{-7}\text{m}^2) \\
G_{\text{O2ManualIsolationVlv}} &\approx 1.358E^{-6}\text{m}^2 \\
\end{aligned}
$$

#### **Step 7 - Write solved Conductances into GUNNS Fluid Circuit Drawing**
- First, open our GUNNS fluid circuit drawing `/Phase1_PartA_Incomplete/GenericEclssPcsFluid.xml`
- Second, substitute our solved values
    - $G_{\text{O2LineIsolationVlv}}$ value into the maxConductivity term for O2ManualIsolationVlv GUNNS link.
    - $G_{\text{O2LineIsolationVlv}}$ value into the maxConductivity term for the O2LineIsolationVlv GUNNS link.

- Third, create two new initial fluid states. 
    - Replace the initialFluidState term of node2 and vol0 with node2Pressure. 
    - Replace the initialFluidState term of node0 and vol1 with node0Pressure
    - These will ensure our sim initializes with expected 2.5psi pressure drop from node1 to node2. As well as the expected 7.5psi pressure drop from node2 to node0.
<p align="center">
  <img src="images/Phase1_PartA/Phase1_PartA_GenericEclssPcsFluid_Incomplete_GUNNS_Drawing_NewFluidStates.png" alt="v" width="300">
</p>

- Fourth, save the changes, then cleanup any potential lingering files, `make clean`
- Fifth, build the sim, `trick-CP`
- Sixth, run the sim, `./S_main_Linux_8.5_x86_64.exe RUN_phase1_partA/input.py`<br>As you see, the mass flowrate (kg/sec) through our two fluid conductors decreases to zero at the exact same time our pressures (kPa) on all three nodes equalize.
<p align="center">
  <img src="images/Phase1_PartA/Phase1_PartA_GenericEclssPcsFluid_Incomplete_GUNNS_Drawing_FINAL_MassFlowrates.png" alt="v" width="700">
</p>
<p align="center">
  <img src="images/Phase1_PartA/Phase1_PartA_GenericEclssPcsFluid_Incomplete_GUNNS_Drawing_FINAL_Pressures.png" alt="v" width="700">
</p>

#### Final Thoughts
- Upon running the sim you will notice that our intial mass flowrate across both fluid conductors is $\approx 0.024\text{kg/sec}$, rather than $0.025\text{kg/sec}$. This is primarily due us rounding and only using the first four significant digits in $G_{\text{O2ManualIsolationVlv}}$ and $G_{\text{LineIsolationVlv}}$.
- As mentioned in Step 6, O2ManualIsolationVlv and O2LineIsolationVlv have approximately (within 1%) the same average density, $\rho_{avg}$. However, increasing your desired potential drops or increasing your absolute pressures at the nodes may cause an increase in the difference bewteen the average density across O2ManualIsolationVlv and average density across LineIsolationVlv. In this scenario it would be more accurate to use the average density of both fluid conductors in Step 6.
- A pressure drop of 2.5psi across O2ManualIsolationVlv and 7.5psi across LineIsolationVlv was chosen in Step 3 to demonstrate a more thorough example. This in turn caused us to create two new (i.e. node2Pressure and node0Pressure) initial fluid states in our drawing. This is fine for our example, however, as we increase the number of nodes and desired expected pressure drops, we may bloat our fluid network drawing with many initial fluid states. Therefore, we could have instead used the same pressure drop of 5psi across both fluid conductors and have $G_{\text{O2ManualIsolationVlv}} = G_{\text{LineIsolationVlv}}$, which would eliminate the need for the node2Pressure initial fluid state. Or, also consider that in a more complicated GUNNS fluid network, there will typically be other GUNNS links that drive the system and will therefore not require specific intiial pressure drops at the start of the sim.
- For a completed example, feel free to use the `/Phase1_PartA_Complete/GenericEclssPcsFluid.xml` GUNNS fluid drawing.

## <ins>Phase 2 - Tuning Pressure-Sensitive Valves</ins>
For background information review this section, [Fluid Aspect Course 5.4: Tuning Pressure-Sensitive Valves](https://github.com/nasa/gunns/wiki/Fluid_Aspect_Course_5_4).


### <ins>Part A - Tune two in series (i.e. Two Stage Regulator) [GunnsFluidRegulatorValve](https://github.com/nasa/gunns/wiki/GunnsFluidRegulatorValve)</ins>
#### Step 1:
Pending...

### <ins>Part B - Tune a single [GunnsFluidCheckValve](https://github.com/nasa/gunns/wiki/GunnsFluidCheckValve)</ins>
#### Step 1:
Pending...


### <ins>Part C - Tune a single [GunnsFluidReliefValve](https://github.com/nasa/gunns/wiki/GunnsFluidReliefValve)</ins>
#### Step 1:
Pending...

## <ins>Phase 3 - Tuning Pumps & Fans</ins>
For background information review this section, [Fluid Aspect Course 5.5: Tuning Pumps & Fans](https://github.com/nasa/gunns/wiki/Fluid_Aspect_Course_5_5).


### <ins>Part A - Tune a single [GunnsGasFan](https://github.com/nasa/gunns/wiki/GunnsGasFan)</ins>
#### Step 1:
Pending...

### <ins>Part B - Tune two [GunnsGasFan](https://github.com/nasa/gunns/wiki/GunnsGasFan) in parallel</ins>
#### Step 1:
Pending...

## <ins>Phase 4 - Tuning Thermal</ins>
For background information review this section, [Fluid Aspect Course 5.6: Tuning Thermal](https://github.com/nasa/gunns/wiki/Fluid_Aspect_Course_5_6).

### <ins>Part A - Tune a single [GunnsFluidCondensingHxSeparator](https://github.com/nasa/gunns/wiki/GunnsFluidCondensingHxSeparator)</ins>
#### Step 1:
Pending...

### <ins>Part B - Tune a single [GunnsFluidValve](https://github.com/nasa/gunns/wiki/GunnsFluidValve)</ins>
#### Step 1:
Pending...
