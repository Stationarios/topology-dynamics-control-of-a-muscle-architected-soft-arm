"""Plot centerline snapshots and tip motion from saved Figure4a observations."""
import argparse
import os
from pathlib import Path
import pickle

ROOT = Path(__file__).resolve().parents[3]
os.environ.setdefault('MPLCONFIGDIR', str(ROOT/'.cache'/'matplotlib'))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', required=True, type=Path)
    args = parser.parse_args()
    import numpy as np
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    with (args.run/'observations.pickle').open('rb') as stream:
        data = pickle.load(stream)
    h = data['histories'][0]
    t, p = np.asarray(h['time']), np.asarray(h['position'])
    out = args.run/'plots'
    out.mkdir(exist_ok=True)
    fig = plt.figure(figsize=(8,7), constrained_layout=True)
    ax = fig.add_subplot(projection='3d')
    for i in np.unique(np.linspace(0,len(t)-1,7).astype(int)):
        ax.plot(*p[i],label=f'{t[i]:.2f} s')
    bounds = np.array([p.min(axis=(0,2)),p.max(axis=(0,2))])
    center = bounds.mean(axis=0); radius = max(np.ptp(bounds,axis=0))/2
    ax.set(xlim=(center[0]-radius,center[0]+radius),ylim=(center[1]-radius,center[1]+radius),zlim=(center[2]-radius,center[2]+radius),xlabel='x (mm)',ylabel='y (mm)',zlabel='z (mm)',title='Figure4a centerline snapshots')
    ax.set_box_aspect((1,1,1)); ax.legend()
    fig.savefig(out/'centerline.png',dpi=180); plt.close(fig)
    fig,ax = plt.subplots(figsize=(8,5),constrained_layout=True)
    for j,label in enumerate('xyz'):
        ax.plot(t,p[:,j,-1],label=label)
    ax.set(xlabel='Time (s)',ylabel='Tip position (mm)'); ax.legend()
    fig.savefig(out/'tip_position.png',dpi=180); plt.close(fig)
    np.savetxt(out/'tip_position.txt',np.column_stack((t,p[:,:,-1])),header='time_s x_mm y_mm z_mm')
    plot_grasp(data, out)
    print('Saved plots:',out)

def plot_grasp(data, out):
    import numpy as np
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    from matplotlib.patches import Circle
    from matplotlib.colors import to_rgb
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    def mesh_triangles(grid):
        a, b = grid[:-1,:-1], grid[1:,:-1]
        c, d = grid[1:,1:], grid[:-1,1:]
        return np.concatenate((np.stack((a,b,c),axis=-2).reshape(-1,3,3),
                               np.stack((a,c,d),axis=-2).reshape(-1,3,3)))

    def shaded_colors(faces, color):
        normals = np.cross(faces[:,1]-faces[:,0], faces[:,2]-faces[:,0])
        normals /= np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-12)
        light = np.array([.4,-.5,.75]); light /= np.linalg.norm(light)
        brightness = .55+.45*np.abs(normals@light)
        return brightness[:,None]*np.array(to_rgb(color))
    histories = data['histories']
    counts = data['rod_counts']
    ns, nr = counts['straight'], counts['ring']
    rings = histories[ns:ns+nr]
    target = histories[ns+nr+counts['helical']]
    time = np.asarray(histories[0]['time'])
    indices = [int(np.argmin(abs(time-v))) for v in range(6)]
    # Surfaces follow the outer transverse-ring centerlines in the saved assembly.
    surfaces = [np.stack([np.asarray(h['position'][i]) for h in rings]) for i in indices]
    targets = [np.asarray(target['position'][i]) for i in indices]
    bounds = np.concatenate([s.transpose(1,0,2).reshape(3,-1) for s in surfaces]+targets,axis=1)
    low, high = bounds.min(axis=1)-15, bounds.max(axis=1)+15
    fig = plt.figure(figsize=(16,9),constrained_layout=True)
    for panel,(i,s,c) in enumerate(zip(indices,surfaces,targets)):
        ax = fig.add_subplot(2,3,panel+1,projection='3d')
        closed = np.concatenate((s,s[:,:,:1]),axis=2)
        arm_faces = mesh_triangles(closed[:,[0,2,1],:].transpose(0,2,1))
        tangent = c[:,-1]-c[:,0]; tangent /= np.linalg.norm(tangent)
        axis = np.eye(3)[np.argmin(abs(tangent))]
        u = np.cross(tangent,axis); u /= np.linalg.norm(u)
        v = np.cross(tangent,u)
        angle = np.linspace(0,2*np.pi,49)
        radius = float(np.asarray(target['radius'][i])[0])
        tube = c[:,[0,-1],None]+radius*(u[:,None,None]*np.cos(angle)+v[:,None,None]*np.sin(angle))
        # Subdivide the cylinder axially so depth sorting resolves its overlap
        # with the arm locally rather than treating the cylinder as one object.
        center_axis = c[:,0,None]+(c[:,-1]-c[:,0])[:,None]*np.linspace(0,1,65)
        tube = center_axis[:,:,None]+radius*(u[:,None,None]*np.cos(angle)+v[:,None,None]*np.sin(angle))
        cylinder_faces = mesh_triangles(tube[[0,2,1]].transpose(1,2,0))
        caps = []
        for end in (0,-1):
            ring = tube[[0,2,1],end,:].T
            center_cap = center_axis[[0,2,1],end]
            caps.extend([[center_cap,ring[k],ring[k+1]] for k in range(len(angle)-1)])
        cylinder_faces = np.concatenate((cylinder_faces,np.asarray(caps)))
        faces = np.concatenate((arm_faces,cylinder_faces))
        colors = np.concatenate((shaded_colors(arm_faces,'#9564b0'),
                                 shaded_colors(cylinder_faces,'#efb36c')))
        ax.add_collection3d(Poly3DCollection(faces,facecolors=colors,
                            edgecolors='none',linewidths=0,antialiased=False,zsort='average'))
        ax.set(xlim=(low[0],high[0]),ylim=(low[2],high[2]),zlim=(low[1],high[1]),
               xlabel='x (mm)',ylabel='z (mm)',zlabel='y (mm)',title=f'{time[i]:.2f} s')
        ax.set_box_aspect((high-low)[[0,2,1]])
        ax.view_init(elev=18,azim=-60)
        ax.set_axis_off()
    fig.suptitle('Cylindrical grasping: saved arm surface and target | published Fig. 5A')
    fig.savefig(out/'grasp_sequence.png',dpi=180)
    fig.savefig(out/'grasp_sequence.svg'); plt.close(fig)
    fig,axes = plt.subplots(2,3,figsize=(13,9),sharex=True,sharey=True,constrained_layout=True)
    for ax,i,c in zip(axes.flat,indices,targets):
        centerline = np.asarray(histories[0]['position'][i])
        outer = [np.asarray(h['position'][i]) for h in histories[1:ns]]
        # Radius from the perimeter longitudinal rods, including their tissue radius.
        radius_arm = np.max(np.stack([np.linalg.norm(q-centerline,axis=0)+
            np.pad(np.asarray(h['radius'][i]),(0,1),mode='edge')
            for q,h in zip(outer,histories[1:ns])]),axis=0)
        segments = np.stack((centerline[[0,2],:-1].T,centerline[[0,2],1:].T),axis=1)
        # Convert physical diameters to display points after fixing axes.
        ax.set(xlim=(low[0],high[0]),ylim=(low[2],high[2]),aspect='equal',
               xlabel='x (mm)',ylabel='z (mm)',title=f'{time[i]:.2f} s')
        fig.canvas.draw()
        scale = ax.get_window_extent().width/(high[0]-low[0])*72/fig.dpi
        ax.add_collection(LineCollection(segments,linewidths=2*radius_arm[:-1]*scale,
                          colors='#9564b0',alpha=.85,capstyle='round'))
        if np.ptp(centerline[0])+np.ptp(centerline[2]) < 1e-6:
            ax.add_patch(Circle(centerline[[0,2],0],radius_arm.max(),facecolor='#9564b0',alpha=.85))
        ax.add_patch(Circle(c[[0,2],0],float(np.asarray(target['radius'][i])[0]),
                            facecolor='#efb36c',edgecolor='#9b651f',alpha=.7))
        ax.grid(alpha=.15)
    fig.suptitle('Projection along initial cylinder axis (+y)')
    fig.savefig(out/'grasp_axial_projection.png',dpi=180); plt.close(fig)

if __name__ == '__main__':
    main()

